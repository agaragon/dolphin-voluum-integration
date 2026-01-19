from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class DataSource(Base):
    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    url = Column(String, nullable=False)
    auth_type = Column(String, nullable=False)  # api_key, oauth, bearer, etc.
    credentials = Column(Text, nullable=False)  # Encrypted JSON string
    headers = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    pipelines = relationship("Pipeline", back_populates="source")


class Transformation(Base):
    __tablename__ = "transformations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    type = Column(String, nullable=False)  # mapping, filter, calculate, custom
    config = Column(JSON, default={})
    script_code = Column(Text, nullable=True)  # For custom Python scripts
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    pipeline_transformations = relationship("PipelineTransformation", back_populates="transformation")


class Destination(Base):
    __tablename__ = "destinations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    api_url = Column(String, nullable=False)
    auth_type = Column(String, nullable=False)
    credentials = Column(Text, nullable=False)  # Encrypted JSON string
    mapping_config = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    pipelines = relationship("Pipeline", back_populates="destination")


class Pipeline(Base):
    __tablename__ = "pipelines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    source_id = Column(Integer, ForeignKey("data_sources.id"), nullable=False)
    destination_id = Column(Integer, ForeignKey("destinations.id"), nullable=False)
    schedule_config = Column(JSON, default={})  # Cron expression and timezone
    enabled = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    source = relationship("DataSource", back_populates="pipelines")
    destination = relationship("Destination", back_populates="pipelines")
    pipeline_transformations = relationship("PipelineTransformation", back_populates="pipeline", cascade="all, delete-orphan")
    executions = relationship("Execution", back_populates="pipeline", cascade="all, delete-orphan")


class PipelineTransformation(Base):
    __tablename__ = "pipeline_transformations"

    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=False)
    transformation_id = Column(Integer, ForeignKey("transformations.id"), nullable=False)
    order = Column(Integer, nullable=False)

    pipeline = relationship("Pipeline", back_populates="pipeline_transformations")
    transformation = relationship("Transformation", back_populates="pipeline_transformations")


class Execution(Base):
    __tablename__ = "executions"

    id = Column(Integer, primary_key=True, index=True)
    pipeline_id = Column(Integer, ForeignKey("pipelines.id"), nullable=False)
    status = Column(String, nullable=False)  # running, success, failed
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    records_processed = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    logs = Column(Text, nullable=True)

    pipeline = relationship("Pipeline", back_populates="executions")

