from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import json
from cryptography.fernet import Fernet
import os

from ..database import get_db
from ..models import DataSource
from ..schemas import DataSourceCreate, DataSourceUpdate, DataSource as DataSourceSchema

router = APIRouter(prefix="/api/sources", tags=["sources"])

# Encryption key for credentials (in production, use proper key management)
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY", Fernet.generate_key().decode())
cipher = Fernet(ENCRYPTION_KEY.encode() if isinstance(ENCRYPTION_KEY, str) else ENCRYPTION_KEY)


def encrypt_credentials(credentials: dict) -> str:
    """Encrypt credentials dictionary"""
    json_str = json.dumps(credentials)
    return cipher.encrypt(json_str.encode()).decode()


def decrypt_credentials(encrypted: str) -> dict:
    """Decrypt credentials string to dictionary"""
    decrypted = cipher.decrypt(encrypted.encode())
    return json.loads(decrypted.decode())


@router.post("", response_model=DataSourceSchema)
def create_source(source: DataSourceCreate, db: Session = Depends(get_db)):
    """Create a new data source"""
    encrypted_creds = encrypt_credentials(source.credentials)
    
    db_source = DataSource(
        name=source.name,
        url=source.url,
        auth_type=source.auth_type,
        credentials=encrypted_creds,
        headers=source.headers or {}
    )
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    
    # Return source with decrypted credentials for response
    response = DataSourceSchema.from_orm(db_source)
    response.credentials = source.credentials
    return response


@router.get("", response_model=List[DataSourceSchema])
def list_sources(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all data sources"""
    sources = db.query(DataSource).offset(skip).limit(limit).all()
    result = []
    for source in sources:
        schema = DataSourceSchema.from_orm(source)
        schema.credentials = decrypt_credentials(source.credentials)
        result.append(schema)
    return result


@router.get("/{source_id}", response_model=DataSourceSchema)
def get_source(source_id: int, db: Session = Depends(get_db)):
    """Get a specific data source"""
    source = db.query(DataSource).filter(DataSource.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    schema = DataSourceSchema.from_orm(source)
    schema.credentials = decrypt_credentials(source.credentials)
    return schema


@router.put("/{source_id}", response_model=DataSourceSchema)
def update_source(source_id: int, source_update: DataSourceUpdate, db: Session = Depends(get_db)):
    """Update a data source"""
    source = db.query(DataSource).filter(DataSource.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    update_data = source_update.dict(exclude_unset=True)
    if "credentials" in update_data:
        update_data["credentials"] = encrypt_credentials(update_data["credentials"])
    
    for key, value in update_data.items():
        setattr(source, key, value)
    
    db.commit()
    db.refresh(source)
    
    schema = DataSourceSchema.from_orm(source)
    schema.credentials = decrypt_credentials(source.credentials) if source.credentials else {}
    return schema


@router.delete("/{source_id}")
def delete_source(source_id: int, db: Session = Depends(get_db)):
    """Delete a data source"""
    source = db.query(DataSource).filter(DataSource.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Data source not found")
    
    db.delete(source)
    db.commit()
    return {"message": "Data source deleted successfully"}

