from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SenderBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=1, max_length=20)
    address: str = Field(min_length=1, max_length=255)


class SenderCreate(SenderBase):
    pass


class SenderUpdate(SenderBase):
    pass


class SenderResponse(SenderBase):
    id: int
