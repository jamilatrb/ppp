from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class RawData(Base):
    __tablename__ = "raw_data"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    dataset_id: Mapped[int] = mapped_column(ForeignKey("datasets.id"), index=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey("resources.id"), index=True)
    row_index: Mapped[int] = mapped_column(Integer, index=True)
    row_json: Mapped[str] = mapped_column(Text)

    region: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    province: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    commune: Mapped[str | None] = mapped_column(String(255), nullable=True)
    year: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    indicator_name: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    indicator_value: Mapped[str | None] = mapped_column(String(255), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)