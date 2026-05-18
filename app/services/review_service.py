from pathlib import Path
from uuid import uuid4

from app.config import Settings
from app.schemas.review import ReviewRequest, ReviewResponse
from contract_review.aggregation.report_builder import MarkdownReportBuilder
from contract_review.chunking.clause_chunker import ClauseChunker
from contract_review.document_parser.parser import DocumentParser
from contract_review.domain.models import Contract
from contract_review.knowledge_base.ingestion import KnowledgeIngestionService
from contract_review.knowledge_base.retriever import KnowledgeRetriever
from contract_review.knowledge_base.vector_store import LocalJsonVectorStore
from contract_review.llm.chat_model import HeuristicContractReviewModel
from contract_review.llm.openai_chat_model import OpenAICompatibleContractReviewModel
from contract_review.review_engines.chunk_review_engine import ChunkReviewEngine
from contract_review.review_engines.hybrid_review_engine import HybridReviewEngine
from contract_review.review_engines.rag_review_engine import RagReviewEngine


class ReviewService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.parser = DocumentParser()
        self.chunker = ClauseChunker(chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)
        self.vector_store = LocalJsonVectorStore(settings.knowledge_index_dir / "knowledge.json")
        self.retriever = KnowledgeRetriever(self.vector_store)
        self.chat_model = self._build_chat_model()
        self.report_builder = MarkdownReportBuilder()

    def _build_chat_model(self):
        if self.settings.llm_provider in {"openai", "openai_compatible", "dashscope"}:
            return OpenAICompatibleContractReviewModel.from_settings(self.settings)
        if self.settings.llm_provider == "auto" and self.settings.llm_api_key:
            return OpenAICompatibleContractReviewModel.from_settings(self.settings)
        return HeuristicContractReviewModel()

    def import_knowledge_file(self, path: Path) -> int:
        return KnowledgeIngestionService(
            parser=self.parser,
            chunker=self.chunker,
            vector_store=self.vector_store,
        ).import_file(path)

    def review(self, request: ReviewRequest, mode: str) -> ReviewResponse:
        contract = self._load_contract(request)
        if mode == "rag":
            report = RagReviewEngine(self.chunker, self.retriever, self.chat_model).review(
                contract, request.review_dimensions
            )
        elif mode == "chunk":
            report = ChunkReviewEngine(self.chunker, self.chat_model).review(contract, request.review_dimensions)
        elif mode == "hybrid":
            report = HybridReviewEngine(self.chunker, self.retriever, self.chat_model).review(
                contract, request.review_dimensions
            )
        else:
            raise ValueError(f"Unsupported review mode: {mode}")

        report_id = uuid4().hex
        report_path = self.settings.reports_dir / f"{report_id}.md"
        report_path.write_text(self.report_builder.build(report), encoding="utf-8")
        return ReviewResponse(report_id=report_id, mode=mode, report=report, report_path=str(report_path))

    def _load_contract(self, request: ReviewRequest) -> Contract:
        if request.contract_text:
            raw_text = request.contract_text
            filename = "inline_contract.txt"
        elif request.contract_path:
            path = Path(request.contract_path)
            raw_text = self.parser.parse(path)
            filename = path.name
        else:
            raise ValueError("contract_text or contract_path is required")

        return Contract(
            id=uuid4().hex,
            filename=filename,
            contract_type=request.contract_type,
            raw_text=raw_text,
            sections=[],
            metadata={},
        )
