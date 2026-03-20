from app.schemas.common import ORMBase


class ThemeOut(ORMBase):
    id: int
    ckan_id: str
    name: str
    title: str | None = None
    description: str | None = None
    image_url: str | None = None
    package_count: int
    is_active: bool