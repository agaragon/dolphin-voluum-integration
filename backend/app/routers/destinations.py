from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import json
from cryptography.fernet import Fernet
import os

from ..database import get_db
from ..models import Destination
from ..schemas import DestinationCreate, DestinationUpdate, Destination as DestinationSchema

router = APIRouter(prefix="/api/destinations", tags=["destinations"])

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


@router.post("", response_model=DestinationSchema)
def create_destination(destination: DestinationCreate, db: Session = Depends(get_db)):
    """Create a new destination"""
    encrypted_creds = encrypt_credentials(destination.credentials)
    
    db_destination = Destination(
        name=destination.name,
        api_url=destination.api_url,
        auth_type=destination.auth_type,
        credentials=encrypted_creds,
        mapping_config=destination.mapping_config or {}
    )
    db.add(db_destination)
    db.commit()
    db.refresh(db_destination)
    
    # Return destination with decrypted credentials for response
    response = DestinationSchema.from_orm(db_destination)
    response.credentials = destination.credentials
    return response


@router.get("", response_model=List[DestinationSchema])
def list_destinations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all destinations"""
    destinations = db.query(Destination).offset(skip).limit(limit).all()
    result = []
    for destination in destinations:
        schema = DestinationSchema.from_orm(destination)
        schema.credentials = decrypt_credentials(destination.credentials)
        result.append(schema)
    return result


@router.get("/{destination_id}", response_model=DestinationSchema)
def get_destination(destination_id: int, db: Session = Depends(get_db)):
    """Get a specific destination"""
    destination = db.query(Destination).filter(Destination.id == destination_id).first()
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    
    schema = DestinationSchema.from_orm(destination)
    schema.credentials = decrypt_credentials(destination.credentials)
    return schema


@router.put("/{destination_id}", response_model=DestinationSchema)
def update_destination(destination_id: int, destination_update: DestinationUpdate, db: Session = Depends(get_db)):
    """Update a destination"""
    destination = db.query(Destination).filter(Destination.id == destination_id).first()
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    
    update_data = destination_update.dict(exclude_unset=True)
    if "credentials" in update_data:
        update_data["credentials"] = encrypt_credentials(update_data["credentials"])
    
    for key, value in update_data.items():
        setattr(destination, key, value)
    
    db.commit()
    db.refresh(destination)
    
    schema = DestinationSchema.from_orm(destination)
    schema.credentials = decrypt_credentials(destination.credentials) if destination.credentials else {}
    return schema


@router.delete("/{destination_id}")
def delete_destination(destination_id: int, db: Session = Depends(get_db)):
    """Delete a destination"""
    destination = db.query(Destination).filter(Destination.id == destination_id).first()
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    
    db.delete(destination)
    db.commit()
    return {"message": "Destination deleted successfully"}

