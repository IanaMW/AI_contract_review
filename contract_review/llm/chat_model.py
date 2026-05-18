from uuid import uuid4

from contract_review.domain.models import ContractSection, KnowledgeItem, RiskItem


class HeuristicContractReviewModel:
    def review_clause(
        self,
        section: ContractSection,
        contract_type: str,
        review_dimensions: list[str],
        knowledge: list[KnowledgeItem] | None = None,
    ) -> list[RiskItem]:
        knowledge = knowledge or []
        risks: list[RiskItem] = []
        content = section.content

        checks = [
            ("违约责任", "违约", "违约责任约定可能不完整", "建议明确双方违约情形、责任边界、赔偿计算方式和责任上限。"),
            ("付款风险", "付款", "付款节点或发票条件可能需要细化", "建议明确付款时间、付款前提、发票类型、逾期付款责任。"),
            ("解除风险", "解除", "解除条件可能缺少通知和结算安排", "建议补充解除通知期限、已履行部分结算、资料返还和后续责任。"),
            ("争议解决", "争议", "争议解决条款可能需要确认管辖方式", "建议明确仲裁或诉讼二选一，并写明机构、地点或管辖法院。"),
            ("保密风险", "保密", "保密范围和期限可能需要进一步明确", "建议明确保密信息范围、例外情形、保密期限和违约责任。"),
            ("知识产权", "知识产权", "知识产权归属或授权边界可能不清晰", "建议明确成果归属、使用范围、第三方侵权责任和交付资料权利。"),
        ]

        for risk_type, keyword, problem, suggestion in checks:
            if keyword in content and self._dimension_enabled(risk_type, review_dimensions):
                risks.append(
                    RiskItem(
                        id=uuid4().hex,
                        clause_id=section.id,
                        clause_title=section.title,
                        risk_level="medium",
                        risk_type=risk_type,
                        problem=problem,
                        evidence=self._evidence(content, keyword),
                        suggestion=suggestion,
                        rewrite=None,
                        knowledge_basis=knowledge[:3],
                    )
                )

        if "甲方" in content and "乙方" in content and "承担全部责任" in content:
            risks.append(
                RiskItem(
                    id=uuid4().hex,
                    clause_id=section.id,
                    clause_title=section.title,
                    risk_level="high",
                    risk_type="责任不对等",
                    problem="片段中出现一方承担全部责任的表述，可能导致责任分配明显不均衡。",
                    evidence=self._evidence(content, "承担全部责任"),
                    suggestion="建议按过错、原因和实际损失设置双方责任，并增加责任限制或免责条件。",
                    rewrite="双方应根据各自过错程度及实际造成的损失承担相应责任。",
                    knowledge_basis=knowledge[:3],
                )
            )

        return risks

    def summarize(self, risk_count: int, high_count: int) -> str:
        if risk_count == 0:
            return "未发现明显风险项，建议结合业务背景进行人工复核。"
        return f"共识别 {risk_count} 个风险项，其中高风险 {high_count} 个。建议优先处理高风险及核心交易条款。"

    def _dimension_enabled(self, risk_type: str, review_dimensions: list[str]) -> bool:
        if not review_dimensions:
            return True
        return any(dimension in risk_type or risk_type in dimension for dimension in review_dimensions)

    def _evidence(self, content: str, keyword: str) -> str:
        index = content.find(keyword)
        if index < 0:
            return content[:180]
        start = max(0, index - 70)
        end = min(len(content), index + 110)
        return content[start:end]
