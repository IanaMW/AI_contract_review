import json
from uuid import uuid4

from openai import OpenAI

from app.config import Settings
from contract_review.domain.models import ContractSection, KnowledgeItem, RiskItem


class OpenAICompatibleContractReviewModel:
    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str,
        temperature: float = 0.6,
        top_p: float = 0.95,
        enable_thinking: bool = False,
    ) -> None:
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.temperature = temperature
        self.top_p = top_p
        self.enable_thinking = enable_thinking

    @classmethod
    def from_settings(cls, settings: Settings) -> "OpenAICompatibleContractReviewModel":
        if not settings.llm_api_key:
            raise ValueError("DASHSCOPE_API_KEY or OPENAI_API_KEY is required when LLM_PROVIDER is openai-compatible")
        if not settings.llm_base_url:
            raise ValueError("LLM_BASE_URL is required when LLM_PROVIDER is openai-compatible")
        if not settings.llm_model:
            raise ValueError("LLM_MODEL is required when LLM_PROVIDER is openai-compatible")
        return cls(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            model=settings.llm_model,
            temperature=settings.llm_temperature,
            top_p=settings.llm_top_p,
            enable_thinking=settings.llm_enable_thinking,
        )

    def review_clause(
        self,
        section: ContractSection,
        contract_type: str,
        review_dimensions: list[str],
        knowledge: list[KnowledgeItem] | None = None,
    ) -> list[RiskItem]:
        knowledge = knowledge or []
        prompt = self._build_review_prompt(section, contract_type, review_dimensions, knowledge)
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self._system_prompt()},
                {"role": "user", "content": prompt},
            ],
            temperature=self.temperature,
            top_p=self.top_p,
            extra_body={"enable_thinking": self.enable_thinking},
        )
        content = completion.choices[0].message.content or "[]"
        return self._parse_risks(content, section, knowledge)

    def summarize(self, risk_count: int, high_count: int) -> str:
        if risk_count == 0:
            return "未发现明显风险项，建议结合业务背景进行人工复核。"
        return f"共识别 {risk_count} 个风险项，其中高风险 {high_count} 个。建议优先处理高风险及核心交易条款。"

    def _system_prompt(self) -> str:
        return (
            "你是一名严谨的中文合同审查专家。"
            "请只输出可解析的 JSON，不要输出 Markdown，不要输出解释性前后缀。"
        )

    def _build_review_prompt(
        self,
        section: ContractSection,
        contract_type: str,
        review_dimensions: list[str],
        knowledge: list[KnowledgeItem],
    ) -> str:
        knowledge_text = "\n\n".join(
            f"[{index}] {item.title}\n来源：{item.source}\n内容：{item.content[:1200]}"
            for index, item in enumerate(knowledge, start=1)
        ) or "无"
        dimensions = "、".join(review_dimensions) if review_dimensions else "通用合同审查维度"
        return f"""
请审查下面的合同片段，并结合给定知识库依据输出风险项。

合同类型：{contract_type}
审查维度：{dimensions}
条款标题：{section.title}

合同片段：
{section.content}

知识库依据：
{knowledge_text}

输出要求：
1. 只输出 JSON 数组。
2. 没有风险时输出 []。
3. risk_level 只能是 low、medium、high。
4. evidence 必须引用合同片段原文或原文摘要。
5. suggestion 应具体可执行。

JSON 字段：
[
  {{
    "risk_level": "medium",
    "risk_type": "付款风险",
    "problem": "问题描述",
    "evidence": "合同原文依据",
    "suggestion": "修改建议",
    "rewrite": "可选的建议改写条款"
  }}
]
""".strip()

    def _parse_risks(self, content: str, section: ContractSection, knowledge: list[KnowledgeItem]) -> list[RiskItem]:
        payload = self._extract_json(content)
        if not isinstance(payload, list):
            return []
        risks: list[RiskItem] = []
        for item in payload:
            if not isinstance(item, dict):
                continue
            problem = str(item.get("problem") or "").strip()
            suggestion = str(item.get("suggestion") or "").strip()
            if not problem or not suggestion:
                continue
            risks.append(
                RiskItem(
                    id=uuid4().hex,
                    clause_id=section.id,
                    clause_title=section.title,
                    risk_level=self._normalize_level(str(item.get("risk_level") or "medium")),
                    risk_type=str(item.get("risk_type") or "合同风险").strip(),
                    problem=problem,
                    evidence=str(item.get("evidence") or section.content[:180]).strip(),
                    suggestion=suggestion,
                    rewrite=str(item.get("rewrite") or "").strip() or None,
                    knowledge_basis=knowledge[:3],
                )
            )
        return risks

    def _extract_json(self, content: str):
        text = content.strip()
        if text.startswith("```"):
            text = text.strip("`").removeprefix("json").strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            start = text.find("[")
            end = text.rfind("]")
            if start >= 0 and end > start:
                return json.loads(text[start : end + 1])
            return []

    def _normalize_level(self, value: str) -> str:
        lowered = value.lower()
        if lowered in {"low", "medium", "high"}:
            return lowered
        if "高" in value:
            return "high"
        if "低" in value:
            return "low"
        return "medium"