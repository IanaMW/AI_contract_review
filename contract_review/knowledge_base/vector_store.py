import json
from pathlib import Path
from uuid import uuid4

from contract_review.domain.models import KnowledgeItem
from contract_review.llm.embedding_model import HashingEmbeddingModel, cosine_similarity


class LocalJsonVectorStore:
    def __init__(self, path: Path, embedding_model: HashingEmbeddingModel | None = None) -> None:
        self.path = path
        self.embedding_model = embedding_model or HashingEmbeddingModel()
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def add(self, item: KnowledgeItem) -> None:
        records = self._load_records()
        records.append({"item": item.model_dump(), "embedding": self.embedding_model.embed(item.content)})
        self._save_records(records)

    def add_text(self, title: str, content: str, source: str, category: str = "通用") -> KnowledgeItem:
        item = KnowledgeItem(id=uuid4().hex, title=title, content=content, source=source, category=category)
        self.add(item)
        return item

    def search(self, query: str, top_k: int = 5) -> list[KnowledgeItem]:
        records = self._load_records()
        if not records:
            return []
        query_embedding = self.embedding_model.embed(query)
        scored: list[tuple[float, KnowledgeItem]] = []
        for record in records:
            score = cosine_similarity(query_embedding, record["embedding"])
            item = KnowledgeItem(**record["item"], score=score)
            scored.append((score, item))
        scored.sort(key=lambda value: value[0], reverse=True)
        return [item for score, item in scored[:top_k] if score > 0]

    def _load_records(self) -> list[dict]:
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save_records(self, records: list[dict]) -> None:
        self.path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
