from fastapi import APIRouter
from sqlalchemy import text

from app.deps import DbSession
from app.schemas import HealthResponse, InfoResponse

router = APIRouter(tags=["service"])


@router.get("/info", summary="What the service does")
def info() -> InfoResponse:
    return InfoResponse(
        project="Eventual sample monotonicity of optimally tuned ridge regression",
        description="Runs and stores experiments on how the risk changes with the training sample size",
        metric="Excess risk E(f(x) - x^T theta*)^2",
        methods=["ols", "ridge_cv", "ridge_oracle", "knn"],
    )


@router.get("/health", summary="Check that the service and the database work")
def health(db: DbSession) -> HealthResponse:
    db.execute(text("SELECT 1"))
    return HealthResponse(status="ok")
