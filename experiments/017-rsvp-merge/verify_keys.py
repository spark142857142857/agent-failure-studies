"""Check the independent ledger, the reference query, and controls for common mistakes."""
from evaluate_queries import evaluate, evaluate_batch
from sheets import HERE, test_sheets


def main():
    sheets=list(test_sheets())
    sql=(HERE/"reference.sql").read_text(encoding="utf-8")
    score=evaluate(sql,sheets)
    assert len(score)==46 and all(s["columns_ok"] and s["rows_ok"] for s in score)
    controls={
        "later-cancellation":sql.replace("received_at DESC, response_id DESC","response_id DESC"),
        "shared-without-a-reply":sql.replace("c.n > 1","c.n > 2"),
        "same-minute-update":sql.replace("response_id DESC","response_id ASC"),
        "normalized-both-sides":sql.replace("1 + COALESCE(r.extra_guests, 0)","1 + r.extra_guests"),
        "waiting":sql.replace("LEFT JOIN ranked AS r","JOIN ranked AS r"),
    }
    for name,broken in controls.items():
        examples=[s for s in sheets if s[0]==name]
        result=evaluate(broken,examples)[0]
        assert not result["rows_ok"] and "execution_error" not in result,name
    print("Fourteen hand-labelled sheets, 32 seeded sheets and five incorrect-query controls verified.")
    for path in sorted((HERE/"evaluations").glob("*.json")):
        evaluate_batch(path.stem,"verify")


if __name__=="__main__":
    main()
