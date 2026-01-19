from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from ..database import get_db
from ..models import Execution
from ..schemas import ExecutionCreate, Execution as ExecutionSchema

router = APIRouter(prefix="/api/executions", tags=["executions"])


@router.post("", response_model=ExecutionSchema)
def create_execution(execution: ExecutionCreate, db: Session = Depends(get_db)):
    """Create a new execution record"""
    db_execution = Execution(
        pipeline_id=execution.pipeline_id,
        status=execution.status,
        records_processed=execution.records_processed,
        error_message=execution.error_message,
        logs=execution.logs
    )
    db.add(db_execution)
    db.commit()
    db.refresh(db_execution)
    return db_execution


@router.get("", response_model=List[ExecutionSchema])
def list_executions(
    pipeline_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List executions, optionally filtered by pipeline"""
    query = db.query(Execution)
    if pipeline_id:
        query = query.filter(Execution.pipeline_id == pipeline_id)
    executions = query.order_by(Execution.started_at.desc()).offset(skip).limit(limit).all()
    return executions


@router.get("/{execution_id}", response_model=ExecutionSchema)
def get_execution(execution_id: int, db: Session = Depends(get_db)):
    """Get a specific execution"""
    execution = db.query(Execution).filter(Execution.id == execution_id).first()
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    return execution


@router.put("/{execution_id}", response_model=ExecutionSchema)
def update_execution(execution_id: int, status: Optional[str] = None, 
                     records_processed: Optional[int] = None,
                     error_message: Optional[str] = None,
                     logs: Optional[str] = None,
                     db: Session = Depends(get_db)):
    """Update an execution (typically to mark as completed)"""
    execution = db.query(Execution).filter(Execution.id == execution_id).first()
    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    if status:
        execution.status = status
    if records_processed is not None:
        execution.records_processed = records_processed
    if error_message is not None:
        execution.error_message = error_message
    if logs is not None:
        execution.logs = logs
    if status in ["success", "failed"]:
        execution.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(execution)
    return execution

