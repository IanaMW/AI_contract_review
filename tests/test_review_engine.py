from contract_review.chunking.clause_chunker import ClauseChunker
from contract_review.domain.models import Contract
from contract_review.llm.chat_model import HeuristicContractReviewModel
from contract_review.review_engines.chunk_review_engine import ChunkReviewEngine


def test_chunk_review_engine_finds_payment_risk() -> None:
    contract = Contract(
        id="c1",
        filename="demo.txt",
        contract_type="采购合同",
        raw_text="第一条 付款\n甲方应在收到发票后付款。\n第二条 争议解决\n双方可协商解决争议。",
    )
    report = ChunkReviewEngine(ClauseChunker(), HeuristicContractReviewModel()).review(contract, [])
    assert report.risk_items
    assert any(risk.risk_type == "付款风险" for risk in report.risk_items)
