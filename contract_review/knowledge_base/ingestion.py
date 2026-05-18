from pathlib import Path

from contract_review.chunking.clause_chunker import ClauseChunker
from contract_review.document_parser.parser import DocumentParser
from contract_review.knowledge_base.vector_store import LocalJsonVectorStore


class KnowledgeIngestionService:
    def __init__(self, parser: DocumentParser, chunker: ClauseChunker, vector_store: LocalJsonVectorStore) -> None:
        self.parser = parser
        self.chunker = chunker
        self.vector_store = vector_store

    def import_file(self, path: Path) -> int:
        text = self.parser.parse(path)
        sections = self.chunker.split(text)
        for index, section in enumerate(sections, start=1):
            title = section.title if section.title.startswith("片段") else f"{path.stem} - {section.title}"
            self.vector_store.add_text(title=title, content=section.content, source=path.name)
        return len(sections)
