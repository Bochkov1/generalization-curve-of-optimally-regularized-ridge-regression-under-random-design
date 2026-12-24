from sqlalchemy import select

from app.db import SessionLocal
from app.models import Experiment
from app.schemas import ExperimentCreate
from app.services.experiments import create_experiment


def seed_if_empty() -> None:
    with SessionLocal() as db:
        if db.scalar(select(Experiment)) is not None:
            return
        for condition_number in [100, 10000]:
            for method in ["ols", "ridge_cv", "ridge_oracle", "knn"]:
                name = method + ", condition number " + str(condition_number)
                create_experiment(db, ExperimentCreate(name=name, method=method, condition_number=condition_number))
