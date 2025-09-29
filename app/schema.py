from pydantic import BaseModel
from typing import List, Optional

class PostCreate(BaseModel):
    content: str
    category: Optional[str] = None
    tags: Optional[List[str]] = []
    has_media: bool = False
    media_urls: Optional[List[str]] = []
    media_types: Optional[List[str]] = []
    published: Optional[bool] = False

class PostUpdate(BaseModel):
    content: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    has_media: Optional[bool] = None
    media_urls: Optional[List[str]] = None
    media_types: Optional[List[str]] = None
    published: Optional[bool] = None

class PostResponse(BaseModel):
    id: int
    content: str
    category: Optional[str]
    tags: Optional[List[str]]
    has_media: bool
    media_urls: Optional[List[str]]
    media_types: Optional[List[str]]
    published: bool
    created_at: str
    updated_at: str