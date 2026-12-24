from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Method = Literal["ols", "ridge_cv", "ridge_oracle", "knn"]
SampleSize = Annotated[int, Field(ge=5, le=1000)]


class InfoResponse(BaseModel):
    project: str
    description: str
    metric: str
    methods: list[str]


class HealthResponse(BaseModel):
    status: str


class TokenRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ExperimentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    method: Method
    dim: int = Field(default=3, ge=1, le=10)
    condition_number: float = Field(default=100, ge=1, le=1e8)
    noise: float = Field(default=0.5, gt=0, le=10)
    sample_sizes: list[SampleSize] = Field(default=[10, 25, 50, 100], min_length=1, max_length=10)
    repetitions: int = Field(default=200, ge=2, le=500)
    seed: int = Field(default=42, ge=0)


class ExperimentOut(ExperimentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_version: str
    status: str
    created_at: datetime


class ExperimentList(BaseModel):
    total: int
    items: list[ExperimentOut]


class MetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    sample_size: int
    excess_risk: float
    std_error: float
    best_lambda: float | None


class ExperimentMetrics(BaseModel):
    experiment_id: int
    method: str
    monotone: bool
    metrics: list[MetricOut]


class CompareItem(BaseModel):
    experiment_id: int
    method: str
    excess_risk: float


class CompareResponse(BaseModel):
    best_method: str
    items: list[CompareItem]


class ForwardRequest(BaseModel):
    experiment_id: int = Field(examples=[2])
    x: list[float] = Field(examples=[[-0.1, 0.34, -0.09]])


class ForwardResponse(BaseModel):
    method: str
    prediction: float
    true_value: float
