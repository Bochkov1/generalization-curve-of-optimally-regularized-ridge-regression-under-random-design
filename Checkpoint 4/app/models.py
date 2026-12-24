from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Experiment(Base):
    __tablename__ = "experiments"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    method: Mapped[str] = mapped_column(String(20), index=True)
    dim: Mapped[int]
    condition_number: Mapped[float]
    noise: Mapped[float]
    sample_sizes: Mapped[list[int]] = mapped_column(JSON)
    repetitions: Mapped[int]
    seed: Mapped[int]
    dataset_version: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(20), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    metrics: Mapped[list["Metric"]] = relationship(cascade="all, delete-orphan", order_by="Metric.sample_size")


class Metric(Base):
    __tablename__ = "metrics"
    id: Mapped[int] = mapped_column(primary_key=True)
    experiment_id: Mapped[int] = mapped_column(ForeignKey("experiments.id", ondelete="CASCADE"), index=True)
    sample_size: Mapped[int]
    excess_risk: Mapped[float]
    std_error: Mapped[float]
    best_lambda: Mapped[float | None]
