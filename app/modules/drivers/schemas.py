from pydantic import BaseModel, ConfigDict, Field


class DriverBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=1, max_length=20)
    vehicle: str = Field(min_length=1, max_length=100)
    zone_id: int = Field(gt=0)


class DriverCreate(DriverBase):
    pass


class DriverUpdate(DriverBase):
    pass


class DriverResponse(DriverBase):
    id: int
