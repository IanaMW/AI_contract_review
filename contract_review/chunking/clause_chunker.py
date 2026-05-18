import re
from uuid import uuid4

from contract_review.domain.models import ContractSection


CLAUSE_HEADING_PATTERN = re.compile(
    r"(?m)^(第[一二三四五六七八九十百千万0-9]+[章节条][^\n]*|[一二三四五六七八九十]+、[^\n]*|\d+(?:\.\d+)*[、.\s][^\n]*)"
)


class ClauseChunker:
    def __init__(self, chunk_size: int = 2500, overlap: int = 300) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split(self, text: str) -> list[ContractSection]:
        normalized = self._normalize(text)
        sections = self._split_by_headings(normalized)
        if not sections:
            sections = self._split_by_length(normalized)

        expanded: list[ContractSection] = []
        for section in sections:
            if len(section.content) <= self.chunk_size:
                expanded.append(section)
            else:
                expanded.extend(self._split_large_section(section))
        return expanded

    def _normalize(self, text: str) -> str:
        lines = [line.strip() for line in text.replace("\r\n", "\n").split("\n")]
        return "\n".join(line for line in lines if line)

    def _split_by_headings(self, text: str) -> list[ContractSection]:
        matches = list(CLAUSE_HEADING_PATTERN.finditer(text))
        if len(matches) < 2:
            return []

        sections: list[ContractSection] = []
        for index, match in enumerate(matches):
            start = match.start()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            content = text[start:end].strip()
            title = match.group(1).strip()[:80]
            sections.append(self._section(title, content, start, end))
        return sections

    def _split_by_length(self, text: str) -> list[ContractSection]:
        sections: list[ContractSection] = []
        start = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            content = text[start:end].strip()
            if content:
                sections.append(self._section(f"片段 {len(sections) + 1}", content, start, end))
            if end == len(text):
                break
            start = max(end - self.overlap, start + 1)
        return sections

    def _split_large_section(self, section: ContractSection) -> list[ContractSection]:
        chunks = self._split_by_length(section.content)
        for index, chunk in enumerate(chunks, start=1):
            chunk.title = f"{section.title} - {index}"
            chunk.start_index += section.start_index
            chunk.end_index += section.start_index
        return chunks

    def _section(self, title: str, content: str, start: int, end: int) -> ContractSection:
        return ContractSection(
            id=uuid4().hex,
            title=title,
            content=content,
            start_index=start,
            end_index=end,
            token_count=max(1, len(content) // 2),
        )
