import asyncio
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from datetime import datetime
import json
from cryptography.fernet import Fernet
import os
import logging

from ..models import Pipeline, DataSource, Destination, Transformation, PipelineTransformation, Execution
from ..services.api_client import APIClient
from ..services.transformation_engine import TransformationEngine

logger = logging.getLogger(__name__)


class PipelineExecutor:
    """Service for executing ETL pipelines"""
    
    def __init__(self, db: Session):
        self.db = db
        self.transformation_engine = TransformationEngine()
    
    def _decrypt_credentials(self, encrypted: str) -> Dict[str, Any]:
        """Decrypt credentials"""
        ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", Fernet.generate_key().decode())
        cipher = Fernet(ENCRYPTION_KEY.encode() if isinstance(ENCRYPTION_KEY, str) else ENCRYPTION_KEY)
        decrypted = cipher.decrypt(encrypted.encode())
        return json.loads(decrypted.decode())
    
    async def execute_pipeline(self, pipeline_id: int) -> Execution:
        """Execute a complete pipeline"""
        pipeline = self.db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
        if not pipeline:
            raise ValueError(f"Pipeline {pipeline_id} not found")
        
        # Create execution record
        execution = Execution(
            pipeline_id=pipeline_id,
            status="running",
            records_processed=0
        )
        self.db.add(execution)
        self.db.commit()
        self.db.refresh(execution)
        
        logs = []
        
        try:
            # Get source configuration
            source = self.db.query(DataSource).filter(DataSource.id == pipeline.source_id).first()
            source_creds = self._decrypt_credentials(source.credentials)
            
            # Initialize API client for source
            source_client = APIClient(
                url=source.url,
                auth_type=source.auth_type,
                credentials=source_creds,
                headers=source.headers or {}
            )
            
            logs.append(f"Fetching data from source: {source.name}")
            
            # Fetch data from source
            source_data = await source_client.fetch()
            
            # Handle different response formats
            if isinstance(source_data, dict):
                # If response has a data/campaigns key, extract it
                records = source_data.get("data", source_data.get("campaigns", [source_data]))
            elif isinstance(source_data, list):
                records = source_data
            else:
                records = [source_data]
            
            if not isinstance(records, list):
                records = [records]
            
            logs.append(f"Fetched {len(records)} records from source")
            
            # Get transformations in order
            tf_links = self.db.query(PipelineTransformation).filter(
                PipelineTransformation.pipeline_id == pipeline_id
            ).order_by(PipelineTransformation.order).all()
            
            transformed_records = records
            
            # Apply transformations
            for tf_link in tf_links:
                transformation = self.db.query(Transformation).filter(
                    Transformation.id == tf_link.transformation_id
                ).first()
                
                if transformation:
                    logs.append(f"Applying transformation: {transformation.name} ({transformation.type})")
                    transformed_records = self.transformation_engine.apply(
                        transformation=transformation,
                        data=transformed_records
                    )
                    logs.append(f"Transformed to {len(transformed_records)} records")
            
            # Get destination configuration
            destination = self.db.query(Destination).filter(Destination.id == pipeline.destination_id).first()
            dest_creds = self._decrypt_credentials(destination.credentials)
            
            # Initialize API client for destination
            dest_client = APIClient(
                url=destination.api_url,
                auth_type=destination.auth_type,
                credentials=dest_creds
            )
            
            logs.append(f"Sending data to destination: {destination.name}")
            
            # Send data to destination
            records_sent = 0
            for record in transformed_records:
                # Apply destination mapping if configured
                mapped_record = self._apply_destination_mapping(record, destination.mapping_config)
                
                await dest_client.post(json_data=mapped_record)
                records_sent += 1
            
            logs.append(f"Successfully sent {records_sent} records to destination")
            
            # Update execution as successful
            execution.status = "success"
            execution.records_processed = records_sent
            execution.logs = "\n".join(logs)
            execution.completed_at = datetime.utcnow()
            
            self.db.commit()
            
            return execution
            
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Pipeline execution failed: {error_msg}", exc_info=True)
            
            logs.append(f"ERROR: {error_msg}")
            
            execution.status = "failed"
            execution.error_message = error_msg
            execution.logs = "\n".join(logs)
            execution.completed_at = datetime.utcnow()
            
            self.db.commit()
            
            return execution
    
    def _apply_destination_mapping(self, record: Dict[str, Any], mapping_config: Dict[str, Any]) -> Dict[str, Any]:
        """Apply field mapping for destination"""
        if not mapping_config:
            return record
        
        mapped = {}
        field_mapping = mapping_config.get("fields", {})
        
        for dest_field, source_field in field_mapping.items():
            if source_field in record:
                mapped[dest_field] = record[source_field]
            elif "." in source_field:
                # Handle nested fields
                value = record
                for key in source_field.split("."):
                    if isinstance(value, dict) and key in value:
                        value = value[key]
                    else:
                        value = None
                        break
                if value is not None:
                    mapped[dest_field] = value
        
        return mapped if mapped else record

