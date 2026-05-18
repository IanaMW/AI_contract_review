from contract_review.domain.models import RiskItem


class RiskMerger:
    def merge(self, risks: list[RiskItem]) -> list[RiskItem]:
        merged: dict[tuple[str, str, str], RiskItem] = {}
        for risk in risks:
            key = (risk.risk_type, risk.problem, risk.suggestion)
            existing = merged.get(key)
            if existing is None:
                merged[key] = risk
                continue
            if risk.risk_level == "high" and existing.risk_level != "high":
                existing.risk_level = "high"
            existing.evidence = self._join_unique(existing.evidence, risk.evidence)
            existing.knowledge_basis = self._merge_knowledge(existing.knowledge_basis, risk.knowledge_basis)
        return sorted(merged.values(), key=lambda item: self._risk_rank(item.risk_level), reverse=True)

    def _join_unique(self, left: str, right: str) -> str:
        return left if right in left else f"{left}\n{right}"

    def _merge_knowledge(self, left: list, right: list) -> list:
        by_id = {item.id: item for item in left}
        for item in right:
            by_id.setdefault(item.id, item)
        return list(by_id.values())[:5]

    def _risk_rank(self, risk_level: str) -> int:
        return {"low": 1, "medium": 2, "high": 3}.get(risk_level, 0)
