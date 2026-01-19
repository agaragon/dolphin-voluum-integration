from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


# Data Source Schemas
class DataSourceBase(BaseModel):
    name: str
    url: str
    auth_type: str
    credentials: Dict[str, Any]
    headers: Optional[Dict[str, str]] = {}


class DataSourceCreate(DataSourceBase):
    pass


class DataSourceUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[str] = None
    auth_type: Optional[str] = None
    credentials: Optional[Dict[str, Any]] = None
    headers: Optional[Dict[str, str]] = None


class DataSource(DataSourceBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Transformation Schemas
class TransformationBase(BaseModel):
    name: str
    type: str  # mapping, filter, calculate, custom
    config: Optional[Dict[str, Any]] = {}
    script_code: Optional[str] = None


class TransformationCreate(TransformationBase):
    pass


class TransformationUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    config: Optional[Dict[str, Any]] = None
    script_code: Optional[str] = None


class Transformation(TransformationBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Destination Schemas
class DestinationBase(BaseModel):
    name: str
    api_url: str
    auth_type: str
    credentials: Dict[str, Any]
    mapping_config: Optional[Dict[str, Any]] = {}


class DestinationCreate(DestinationBase):
    pass


class DestinationUpdate(BaseModel):
    name: Optional[str] = None
    api_url: Optional[str] = None
    auth_type: Optional[str] = None
    credentials: Optional[Dict[str, Any]] = None
    mapping_config: Optional[Dict[str, Any]] = None


class Destination(DestinationBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Pipeline Schemas
class PipelineTransformationLink(BaseModel):
    transformation_id: int
    order: int


class PipelineBase(BaseModel):
    name: str
    source_id: int
    destination_id: int
    schedule_config: Optional[Dict[str, Any]] = {}
    enabled: bool = True
    transformations: Optional[List[PipelineTransformationLink]] = []


class PipelineCreate(PipelineBase):
    pass


class PipelineUpdate(BaseModel):
    name: Optional[str] = None
    source_id: Optional[int] = None
    destination_id: Optional[int] = None
    schedule_config: Optional[Dict[str, Any]] = None
    enabled: Optional[bool] = None
    transformations: Optional[List[PipelineTransformationLink]] = None


class Pipeline(PipelineBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Execution Schemas
class ExecutionBase(BaseModel):
    pipeline_id: int
    status: str
    records_processed: int = 0
    error_message: Optional[str] = None
    logs: Optional[str] = None


class ExecutionCreate(ExecutionBase):
    pass


class Execution(ExecutionBase):
    id: int
    started_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Flow Schema
class FlowNode(BaseModel):
    id: str
    type: str
    data: Dict[str, Any]
    position: Dict[str, float]


class FlowEdge(BaseModel):
    id: str
    source: str
    target: str


class FlowResponse(BaseModel):
    nodes: List[FlowNode]
    edges: List[FlowEdge]

