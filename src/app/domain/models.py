from enum import Enum
from pydantic import BaseModel, Field


class Priority(str, Enum):
    baixa = "baixa"
    media = "media"
    alta = "alta"


class RouteStatus(str, Enum):
    recalculada = "rota recalculada"
    fallback = "rota recalculada com fallback"
    cache = "rota recuperada do cache em modo degradado"


class RouteRequest(BaseModel):
    delivery_id: str = Field(min_length=3, examples=["ENT-1001"])
    origin: str = Field(min_length=2, examples=["Centro de Distribuição"])
    destination: str = Field(min_length=2, examples=["Cliente Corporativo A"])
    priority: Priority = Priority.media


class RouteResponse(BaseModel):
    delivery_id: str
    provider_used: str
    fallback_used: bool
    estimated_minutes: int
    status: str


class GpsEvent(BaseModel):
    vehicle_id: str = Field(min_length=2, examples=["VEI-01"])
    delivery_id: str = Field(min_length=3, examples=["ENT-1001"])
    latitude: float = Field(examples=[-16.3285])
    longitude: float = Field(examples=[-48.9534])


class GpsEventResponse(BaseModel):
    delivery_id: str
    vehicle_id: str
    status: str


class HealthResponse(BaseModel):
    status: str
    service: str
    architecture: str
