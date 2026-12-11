from pydantic import BaseModel
from typing import Any


class LoginRequest(BaseModel):
    email: str
    password: str


class APIError(BaseModel):
    key: str
    value: str


class LoginResponse(BaseModel):
    errors: list[APIError] | None = None
    message: str
    data: Any | None = None

