from pydantic import BaseModel, Field


class ContractSection(BaseModel):
    id: str
    title: str
    content: str
    start_index: int
    end_index: int
    token_count: int


class Contract(BaseModel):
    id: str
    filename: str
    contract_type: str
    raw_text: str
    sections: list[ContractSection] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)


class KnowledgeItem(BaseModel):
    id: str
    title: str
    content: str
    source: str
    category: str = "通用"
    contract_type: str = "通用合同"
    risk_level: str = "medium"
    tags: list[str] = Field(default_factory=list)
    score: float | None = None


class RiskItem(BaseModel):
    id: str
    clause_id: str
    clause_title: str
    risk_level: str
    risk_type: str
    problem: str
    evidence: str
    suggestion: str
    rewrite: str | None = None
    knowledge_basis: list[KnowledgeItem] = Field(default_factory=list)


class ReviewReport(BaseModel):
    contract_id: str
    contract_name: str
    contract_type: str
    summary: str
    risk_items: list[RiskItem] = Field(default_factory=list)
    missing_clauses: list[dict] = Field(default_factory=list)
    consistency_issues: list[dict] = Field(default_factory=list)
    overall_risk_level: str = "low"
