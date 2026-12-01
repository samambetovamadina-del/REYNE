
from pydantic import BaseModel


# Схема JWT-токена
class Token(BaseModel):
    access_token: str
    token_type: str


# Схема данных внутри токена
class TokenData(BaseModel):
    email: str | None = None
