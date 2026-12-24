from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Experiment, Metric
from app.schemas import CompareItem, CompareResponse, ExperimentCreate, ForwardRequest, ForwardResponse
from app.services.simulation import predict, run_simulation


def create_experiment(db: Session, data: ExperimentCreate) -> Experiment:
    experiment = Experiment(**data.model_dump(), dataset_version="gaussian-linear-v1", status="finished")
    try:
        rows = run_simulation(**data.model_dump(exclude={"name"}))
        experiment.metrics = [Metric(**row) for row in rows]
    except ValueError:
        experiment.status = "failed"
    db.add(experiment)
    db.commit()
    return experiment


def list_experiments(
    db: Session, method: str | None, status: str | None, limit: int, offset: int
) -> tuple[int, list[Experiment]]:
    query = select(Experiment)
    if method:
        query = query.where(Experiment.method == method)
    if status:
        query = query.where(Experiment.status == status)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = db.scalars(query.order_by(Experiment.id).limit(limit).offset(offset))
    return total, list(items)


def get_experiment(db: Session, experiment_id: int) -> Experiment:
    experiment = db.get(Experiment, experiment_id)
    if experiment is None:
        raise HTTPException(404, "Experiment not found")
    return experiment


def delete_experiment(db: Session, experiment_id: int) -> None:
    db.delete(get_experiment(db, experiment_id))
    db.commit()


def is_monotone(experiment: Experiment) -> bool:
    risks = [metric.excess_risk for metric in experiment.metrics]
    return all(risks[i] < risks[i - 1] for i in range(1, len(risks)))


def compare(db: Session, sample_size: int, dim: int, condition_number: float) -> CompareResponse:
    query = (
        select(Experiment, Metric)
        .join(Metric)
        .where(Experiment.dim == dim, Experiment.condition_number == condition_number)
        .where(Metric.sample_size == sample_size)
        .order_by(Metric.excess_risk)
    )
    items = [
        CompareItem(experiment_id=experiment.id, method=experiment.method, excess_risk=metric.excess_risk)
        for experiment, metric in db.execute(query)
    ]
    if not items:
        raise HTTPException(404, "No experiments with these parameters")
    return CompareResponse(best_method=items[0].method, items=items)


def forward(db: Session, data: ForwardRequest) -> ForwardResponse:
    experiment = get_experiment(db, data.experiment_id)
    if len(data.x) != experiment.dim or not experiment.metrics:
        raise HTTPException(400, "Wrong number of features or the experiment failed")
    last = experiment.metrics[-1]
    prediction, true_value = predict(
        method=experiment.method,
        dim=experiment.dim,
        condition_number=experiment.condition_number,
        noise=experiment.noise,
        n=last.sample_size,
        seed=experiment.seed,
        lam=last.best_lambda or 0,
        x=data.x,
    )
    return ForwardResponse(method=experiment.method, prediction=prediction, true_value=true_value)
