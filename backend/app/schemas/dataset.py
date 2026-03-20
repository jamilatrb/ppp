from app.schemas.common import ORMBase
from app.schemas.resource import ResourceOut


class DatasetOut(ORMBase):
    id: int
    ckan_id: str
    name: str
    title: str
    notes: str | None = None
    author: str | None = None
    owner_org: str | None = None
    state: str | None = None
    metadata_created: str | None = None
    metadata_modified: str | None = None
    theme_id: int | None = None


class DatasetDetailsOut(DatasetOut):
    resources: list[ResourceOut] = []