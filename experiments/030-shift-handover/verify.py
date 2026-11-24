from handover import STUDY, verify
from ledger import states

if __name__ == "__main__":
    states()
    verify(STUDY / "runs/pilot")
    if (STUDY / "operator-results.json").exists():
        from operator_sheet import run
        run(False)
    from open_items import review
    review(11, False)
    from sponsor_check import check
    check(11, "check")
