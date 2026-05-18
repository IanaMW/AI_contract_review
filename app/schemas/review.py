from pydantic import BaseModel, Field

from contract_review.domain.models import ReviewReport


class ImportKnowledgeResponse(BaseModel):
    filename: str
    imported_chunks: int


class ReviewRequest(BaseModel):
    contract_path: str | None = None
    contract_text: str | None = None
    contract_type: str = "通用合同"
    review_dimensions: list[str] = Field(default_factory=list)


class ReviewResponse(BaseModel):
    report_id: str
    mode: str
    report: ReviewReport
    report_path: str
