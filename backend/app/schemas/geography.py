from pydantic import BaseModel


class GeographyListResponse(BaseModel):
    items: list[str]
    