from contract_review.chunking.clause_chunker import ClauseChunker


def test_clause_chunker_splits_numbered_clauses() -> None:
    text = "第一条 合同主体\n甲方与乙方签订合同。\n第二条 付款\n乙方完成交付后甲方付款。"
    sections = ClauseChunker().split(text)
    assert len(sections) == 2
    assert sections[0].title.startswith("第一条")
    assert "付款" in sections[1].content
