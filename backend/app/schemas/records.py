from pydantic import BaseModel, ConfigDict


class RawDataOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: int
    resource_id: int
    row_index: int
    row_json: str
    region: str | None = None
    province: str | None = None
    commune: str | None = None
    year: int | None = None
    indicator_name: str | None = None
    indicator_value: str | None = None


class RawDataListResponse(BaseModel):
    total: int
    page: int
    limit: int
    items: list[RawDataOut]