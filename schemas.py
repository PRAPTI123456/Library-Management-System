from pydantic import BaseModel
from typing import Optional

class BookCreate(BaseModel):
    title:  str
    author: str
    genre:  Optional[str] = None
    price:  Optional[float] = None
    year:   Optional[int] = None

class BookUpdate(BaseModel):
    title:  Optional[str] = None
    author: Optional[str] = None
    genre:  Optional[str] = None
    price:  Optional[float] = None
    year:   Optional[int] = None