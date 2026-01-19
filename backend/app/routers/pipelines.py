from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import Pipeline, PipelineTransformation
from ..schemas import PipelineCreate, PipelineUpdate, Pipeline as PipelineSchema, FlowResponse, FlowNode, FlowEdge
from ..services.scheduler import scheduler_service
from ..services.pipeline_executor import PipelineExecutor

router = APIRouter(prefix="/api/pipelines", tags=["pipelines"])


@router.post("", response_model=PipelineSchema)
def create_pipeline(pipeline: PipelineCreate, db: Session = Depends(get_db)):
    """Create a new pipeline"""
    # Verify source and destination exist
    from ..models import DataSource, Destination
    source = db.query(DataSource).filter(DataSource.id == pipeline.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    destination = db.query(Destination).filter(Destination.id == pipeline.destination_id).first()
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    
    db_pipeline = Pipeline(
        name=pipeline.name,
        source_id=pipeline.source_id,
        destination_id=pipeline.destination_id,
        schedule_config=pipeline.schedule_config or {},
        enabled=pipeline.enabled
    )
    db.add(db_pipeline)
    db.flush()  # Get the pipeline ID
    
    # Add transformations
    if pipeline.transformations:
        for tf_link in sorted(pipeline.transformations, key=lambda x: x.order):
            db_tf_link = PipelineTransformation(
                pipeline_id=db_pipeline.id,
                transformation_id=tf_link.transformation_id,
                order=tf_link.order
            )
            db.add(db_tf_link)
    
    db.commit()
    db.refresh(db_pipeline)
    
    # Schedule pipeline if enabled
    if db_pipeline.enabled:
        scheduler_service.schedule_pipeline(db_pipeline, db)
    
    return db_pipeline


@router.get("", response_model=List[PipelineSchema])
def list_pipelines(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all pipelines"""
    pipelines = db.query(Pipeline).offset(skip).limit(limit).all()
    return pipelines


@router.get("/{pipeline_id}", response_model=PipelineSchema)
def get_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """Get a specific pipeline"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    return pipeline


@router.put("/{pipeline_id}", response_model=PipelineSchema)
def update_pipeline(pipeline_id: int, pipeline_update: PipelineUpdate, db: Session = Depends(get_db)):
    """Update a pipeline"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    update_data = pipeline_update.dict(exclude_unset=True)
    transformations = update_data.pop("transformations", None)
    
    # Update basic fields
    for key, value in update_data.items():
        setattr(pipeline, key, value)
    
    # Update transformations if provided
    if transformations is not None:
        # Delete existing transformations
        db.query(PipelineTransformation).filter(
            PipelineTransformation.pipeline_id == pipeline_id
        ).delete()
        
        # Add new transformations
        for tf_link in sorted(transformations, key=lambda x: x.order):
            db_tf_link = PipelineTransformation(
                pipeline_id=pipeline_id,
                transformation_id=tf_link.transformation_id,
                order=tf_link.order
            )
            db.add(db_tf_link)
    
    db.commit()
    db.refresh(pipeline)
    
    # Reschedule if enabled status changed
    if "enabled" in update_data or "schedule_config" in update_data:
        if pipeline.enabled:
            scheduler_service.schedule_pipeline(pipeline, db)
        else:
            scheduler_service.unschedule_pipeline(pipeline_id)
    
    return pipeline


@router.delete("/{pipeline_id}")
def delete_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """Delete a pipeline"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    # Unschedule if scheduled
    scheduler_service.unschedule_pipeline(pipeline_id)
    
    db.delete(pipeline)
    db.commit()
    return {"message": "Pipeline deleted successfully"}


@router.post("/{pipeline_id}/execute")
async def execute_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """Manually execute a pipeline"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    executor = PipelineExecutor(db)
    execution = await executor.execute_pipeline(pipeline_id)
    
    return {
        "execution_id": execution.id,
        "status": execution.status,
        "records_processed": execution.records_processed
    }


@router.post("/{pipeline_id}/start")
def start_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """Start scheduling a pipeline"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    if not pipeline.schedule_config:
        raise HTTPException(status_code=400, detail="Pipeline has no schedule configuration")
    
    pipeline.enabled = True
    db.commit()
    
    scheduler_service.schedule_pipeline(pipeline, db)
    
    return {"message": "Pipeline started", "status": scheduler_service.get_job_status(pipeline_id)}


@router.post("/{pipeline_id}/stop")
def stop_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """Stop scheduling a pipeline"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    pipeline.enabled = False
    db.commit()
    
    scheduler_service.unschedule_pipeline(pipeline_id)
    
    return {"message": "Pipeline stopped"}


@router.get("/{pipeline_id}/status")
def get_pipeline_status(pipeline_id: int, db: Session = Depends(get_db)):
    """Get pipeline scheduling status"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    status = scheduler_service.get_job_status(pipeline_id)
    status["enabled"] = pipeline.enabled
    
    return status


@router.get("/{pipeline_id}/flow", response_model=FlowResponse)
def get_pipeline_flow(pipeline_id: int, db: Session = Depends(get_db)):
    """Get flowchart representation of a pipeline"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    nodes = []
    edges = []
    
    # Source node
    source_node = FlowNode(
        id="source",
        type="source",
        data={"label": pipeline.source.name, "source_id": pipeline.source_id},
        position={"x": 100, "y": 200}
    )
    nodes.append(source_node)
    
    # Transformation nodes
    tf_links = db.query(PipelineTransformation).filter(
        PipelineTransformation.pipeline_id == pipeline_id
    ).order_by(PipelineTransformation.order).all()
    
    prev_node_id = "source"
    x_pos = 300
    
    for idx, tf_link in enumerate(tf_links):
        from ..models import Transformation
        transformation = db.query(Transformation).filter(
            Transformation.id == tf_link.transformation_id
        ).first()
        
        if transformation:
            node_id = f"transform_{transformation.id}"
            tf_node = FlowNode(
                id=node_id,
                type="transformation",
                data={
                    "label": transformation.name,
                    "transformation_id": transformation.id,
                    "type": transformation.type
                },
                position={"x": x_pos, "y": 200}
            )
            nodes.append(tf_node)
            
            # Edge from previous node
            edge = FlowEdge(
                id=f"edge_{prev_node_id}_{node_id}",
                source=prev_node_id,
                target=node_id
            )
            edges.append(edge)
            
            prev_node_id = node_id
            x_pos += 300
    
    # Destination node
    dest_node = FlowNode(
        id="destination",
        type="destination",
        data={"label": pipeline.destination.name, "destination_id": pipeline.destination_id},
        position={"x": x_pos, "y": 200}
    )
    nodes.append(dest_node)
    
    # Edge to destination
    edge = FlowEdge(
        id=f"edge_{prev_node_id}_destination",
        source=prev_node_id,
        target="destination"
    )
    edges.append(edge)
    
    return FlowResponse(nodes=nodes, edges=edges)

