from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RecipientBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=255)
    phone: str = Field(min_length=1, max_length=20)
    address: str = Field(min_length=1, max_length=255)


class RecipientCreate(RecipientBase):
    pass


class RecipientUpdate(RecipientBase):
    pass


class RecipientResponse(RecipientBase):
    id: int
