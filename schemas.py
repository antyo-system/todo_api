from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Literal


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class TokenOut(BaseModel):
    token: str


class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    is_done: Optional[bool] = None


class TodoOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    is_done: bool

    class Config:
        from_attributes = True


class TodoListOut(BaseModel):
    data: list[TodoOut]
    page: int
    limit: int
    total: int


SortField = Literal["created_at", "title", "is_done", "id"]
SortOrder = Literal["asc", "desc"]
