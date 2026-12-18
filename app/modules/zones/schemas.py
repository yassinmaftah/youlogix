from pydantic import BaseModel, ConfigDict, Field


class ZoneBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    postal_code: str = Field(min_length=1, max_length=10)


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(ZoneBase):
    pass


class ZoneResponse(ZoneBase):
    id: int
