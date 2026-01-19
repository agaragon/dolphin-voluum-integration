from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import Transformation
from ..schemas import TransformationCreate, TransformationUpdate, Transformation as TransformationSchema

router = APIRouter(prefix="/api/transformations", tags=["transformations"])


@router.post("", response_model=TransformationSchema)
def create_transformation(transformation: TransformationCreate, db: Session = Depends(get_db)):
    """Create a new transformation"""
    db_transformation = Transformation(
        name=transformation.name,
        type=transformation.type,
        config=transformation.config or {},
        script_code=transformation.script_code
    )
    db.add(db_transformation)
    db.commit()
    db.refresh(db_transformation)
    return db_transformation


@router.get("", response_model=List[TransformationSchema])
def list_transformations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all transformations"""
    transformations = db.query(Transformation).offset(skip).limit(limit).all()
    return transformations


@router.get("/{transformation_id}", response_model=TransformationSchema)
def get_transformation(transformation_id: int, db: Session = Depends(get_db)):
    """Get a specific transformation"""
    transformation = db.query(Transformation).filter(Transformation.id == transformation_id).first()
    if not transformation:
        raise HTTPException(status_code=404, detail="Transformation not found")
    return transformation


@router.put("/{transformation_id}", response_model=TransformationSchema)
def update_transformation(transformation_id: int, transformation_update: TransformationUpdate, db: Session = Depends(get_db)):
    """Update a transformation"""
    transformation = db.query(Transformation).filter(Transformation.id == transformation_id).first()
    if not transformation:
        raise HTTPException(status_code=404, detail="Transformation not found")
    
    update_data = transformation_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(transformation, key, value)
    
    db.commit()
    db.refresh(transformation)
    return transformation


@router.delete("/{transformation_id}")
def delete_transformation(transformation_id: int, db: Session = Depends(get_db)):
    """Delete a transformation"""
    transformation = db.query(Transformation).filter(Transformation.id == transformation_id).first()
    if not transformation:
        raise HTTPException(status_code=404, detail="Transformation not found")
    
    db.delete(transformation)
    db.commit()
    return {"message": "Transformation deleted successfully"}

