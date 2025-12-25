from pydantic import BaseModel
from typing import List, Optional


class SearchRequest(BaseModel):
    keyword: str
    limit: int = 5
    time_range: str = ''
    # time_range 示例: "[202301010000 TO 202312312359]"
    # 参考 arxiv 语法: submittedDate:[from TO to]


class SyncRequest(BaseModel):
    paper_ids: List[str]
    # 接收 Short ID 列表，例如 ["2310.00001", "2105.12345"]


class AuthorModel(BaseModel):
    name: str


class PaperResponse(BaseModel):
    id: str  # Short ID
    title: str
    summary: str
    published: str
    authors: List[str]
    pdf_url: str
    primary_category: str


class PaperTextResponse(BaseModel):
    id: str
    text: str
    truncated: bool


class PaperListItem(BaseModel):
    id: str
    name: str