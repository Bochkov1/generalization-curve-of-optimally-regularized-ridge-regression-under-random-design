from fastapi import APIRouter

from app.deps import DbSession
from app.schemas import CompareResponse, ForwardRequest, ForwardResponse
from app.services import experiments as service

router = APIRouter(tags=["models"])


@router.get(
    "/models/compare",
    responses={404: {"description": "No experiments with these parameters"}},
    summary="Compare methods by excess risk",
)
def compare(db: DbSession, sample_size: int = 100, dim: int = 3, condition_number: float = 100) -> CompareResponse:
    return service.compare(db, sample_size, dim, condition_number)


@router.post(
    "/forward",
    responses={400: {"description": "Wrong number of features"}, 404: {"description": "Experiment not found"}},
    summary="Prediction of the experiment's model at a point x",
)
def forward(data: ForwardRequest, db: DbSession) -> ForwardResponse:
    return service.forward(db, data)
