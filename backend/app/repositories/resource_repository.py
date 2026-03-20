from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.resource import Resource


class ResourceRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_by_dataset_id(self, dataset_id: int):
        stmt = select(Resource).where(Resource.dataset_id == dataset_id).order_by(Resource.name.asc().nullslast())
        return self.db.execute(stmt).scalars().all()

    def upsert(self, payload: dict) -> Resource:
        resource = self.db.execute(select(Resource).where(Resource.ckan_id == payload["ckan_id"])).scalar_one_or_none()
        if not resource:
            resource = Resource(**payload)
            self.db.add(resource)
        else:
            for key, value in payload.items():
                setattr(resource, key, value)
        self.db.flush()
        return resource