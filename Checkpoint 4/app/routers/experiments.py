from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query

from app.deps import DbSession, require_admin
from app.models import Experiment
from app.schemas import ExperimentCreate, ExperimentList, ExperimentMetrics, ExperimentOut, Method, MetricOut
from app.services import experiments as service

router = APIRouter(prefix="/experiments", tags=["experiments"])

NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"description": "Experiment not found"}}
AUTH: dict[int | str, dict[str, Any]] = {
    401: {"description": "No token or wrong token"},
    403: {"description": "Admin role required"},
}


@router.get("", summary="List of experiments with filters and pagination")
def list_experiments(
    db: DbSession,
    method: Method | None = None,
    status: Literal["finished", "failed"] | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> ExperimentList:
    total, items = service.list_experiments(db, method, status, limit, offset)
    return ExperimentList(total=total, items=[ExperimentOut.model_validate(item) for item in items])


@router.post(
    "",
    status_code=201,
    response_model=ExperimentOut,
    dependencies=[Depends(require_admin)],
    responses=AUTH,
    summary="Run an experiment (admin only)",
)
def create_experiment(data: ExperimentCreate, db: DbSession) -> Experiment:
    return service.create_experiment(db, data)


@router.get("/{experiment_id}", response_model=ExperimentOut, responses=NOT_FOUND, summary="One experiment")
def get_experiment(experiment_id: int, db: DbSession) -> Experiment:
    return service.get_experiment(db, experiment_id)


@router.get("/{experiment_id}/metrics", responses=NOT_FOUND, summary="Risk for every sample size")
def get_metrics(experiment_id: int, db: DbSession) -> ExperimentMetrics:
    experiment = service.get_experiment(db, experiment_id)
    return ExperimentMetrics(
        experiment_id=experiment.id,
        method=experiment.method,
        monotone=service.is_monotone(experiment),
        metrics=[MetricOut.model_validate(metric) for metric in experiment.metrics],
    )


@router.delete(
    "/{experiment_id}",
    status_code=204,
    dependencies=[Depends(require_admin)],
    responses={**AUTH, **NOT_FOUND},
    summary="Delete an experiment (admin only)",
)
def delete_experiment(experiment_id: int, db: DbSession) -> None:
    service.delete_experiment(db, experiment_id)
