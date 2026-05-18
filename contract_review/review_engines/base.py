from contract_review.aggregation.risk_merger import RiskMerger
from contract_review.domain.models import Contract, ReviewReport, RiskItem
from contract_review.llm.chat_model import HeuristicContractReviewModel


class ReportFactory:
    def __init__(self, chat_model: HeuristicContractReviewModel) -> None:
        self.chat_model = chat_model
        self.risk_merger = RiskMerger()

    def build(self, contract: Contract, risks: list[RiskItem]) -> ReviewReport:
        merged = self.risk_merger.merge(risks)
        high_count = sum(1 for risk in merged if risk.risk_level == "high")
        return ReviewReport(
            contract_id=contract.id,
            contract_name=contract.filename,
            contract_type=contract.contract_type,
            summary=self.chat_model.summarize(len(merged), high_count),
            risk_items=merged,
            missing_clauses=self._missing_clauses(contract.raw_text),
            consistency_issues=[],
            overall_risk_level=self._overall_level(merged),
        )

    def _missing_clauses(self, text: str) -> list[dict]:
        required = ["违约", "争议", "解除", "保密"]
        return [
            {"clause": keyword, "suggestion": f"建议补充或确认{keyword}相关条款。"}
            for keyword in required
            if keyword not in text
        ]

    def _overall_level(self, risks: list[RiskItem]) -> str:
        if any(risk.risk_level == "high" for risk in risks):
            return "high"
        if risks:
            return "medium"
        return "low"
