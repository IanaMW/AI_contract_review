from contract_review.domain.models import ContractSection, KnowledgeItem
from contract_review.knowledge_base.vector_store import LocalJsonVectorStore


class KnowledgeRetriever:
    def __init__(self, vector_store: LocalJsonVectorStore) -> None:
        self.vector_store = vector_store

    def retrieve_for_section(
        self,
        section: ContractSection,
        contract_type: str,
        review_dimensions: list[str],
        top_k: int = 5,
    ) -> list[KnowledgeItem]:
        dimension_text = " ".join(review_dimensions)
        query = f"{contract_type} {section.title} {dimension_text} {section.content[:800]}"
        return self.vector_store.search(query, top_k=top_k)
