from contract_review.chunking.clause_chunker import ClauseChunker
from contract_review.domain.models import Contract
from contract_review.knowledge_base.retriever import KnowledgeRetriever
from contract_review.llm.chat_model import HeuristicContractReviewModel
from contract_review.review_engines.base import ReportFactory


class RagReviewEngine:
    def __init__(self, chunker: ClauseChunker, retriever: KnowledgeRetriever, chat_model: HeuristicContractReviewModel) -> None:
        self.chunker = chunker
        self.retriever = retriever
        self.chat_model = chat_model
        self.report_factory = ReportFactory(chat_model)

    def review(self, contract: Contract, review_dimensions: list[str]):
        sections = self.chunker.split(contract.raw_text)
        risks = []
        for section in sections:
            knowledge = self.retriever.retrieve_for_section(section, contract.contract_type, review_dimensions)
            risks.extend(self.chat_model.review_clause(section, contract.contract_type, review_dimensions, knowledge))
        return self.report_factory.build(contract, risks)
