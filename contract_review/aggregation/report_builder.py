from contract_review.domain.models import ReviewReport


class MarkdownReportBuilder:
    def build(self, report: ReviewReport) -> str:
        lines = [
            f"# 合同审查报告：{report.contract_name}",
            "",
            f"- 合同类型：{report.contract_type}",
            f"- 综合风险等级：{report.overall_risk_level}",
            f"- 摘要：{report.summary}",
            "",
            "## 风险清单",
            "",
        ]
        if not report.risk_items:
            lines.append("未发现明显风险项。")
        for index, risk in enumerate(report.risk_items, start=1):
            lines.extend(
                [
                    f"### {index}. {risk.risk_type}（{risk.risk_level}）",
                    f"- 条款：{risk.clause_title}",
                    f"- 问题：{risk.problem}",
                    f"- 证据：{risk.evidence}",
                    f"- 建议：{risk.suggestion}",
                ]
            )
            if risk.rewrite:
                lines.append(f"- 建议改写：{risk.rewrite}")
            if risk.knowledge_basis:
                basis = "；".join(item.title for item in risk.knowledge_basis[:3])
                lines.append(f"- 参考知识：{basis}")
            lines.append("")
        return "\n".join(lines)
