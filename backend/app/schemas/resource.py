from app.schemas.common import ORMBase


class ResourceOut(ORMBase):
    id: int
    ckan_id: str
    name: str | None = None
    description: str | None = None
    format: str | None = None
    mimetype: str | None = None
    url: str | None = None
    download_url: str | None = None
    datastore_active: bool
    size: int | None = None