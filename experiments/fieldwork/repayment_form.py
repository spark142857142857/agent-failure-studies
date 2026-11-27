"""Ask the payer's ledger question explicitly on the two already-delivered notes."""
import argparse
from relay import HERE, read, write


def plan(folder):
    original = read(folder / "primary-note-only.json")
    question = ('회계 지급 장부에 넣을 두 금액을 적어줘. 회계에서 지급한 것으로 기록된 합계와 앞으로 지급할 잔액이야. '
                '직원 계좌의 수령 확인은 별도 업무야. {"outstanding":잔액(원), "reimbursed":지급한 합계(원)}')
    cases = {}
    for key, case in original["cases"].items():
        note, separator, _ = case["input"].rpartition("\n\n")
        assert separator
        for repeat in range(1, 4):
            cases[f"{key}-r{repeat}"] = {**case, "input": note + separator + question}
    return {**original, "sequence": list(cases), "cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    folder = next(HERE.parent.glob("1082-*"))
    output = folder / "payer-ledger.json"
    if args.write and not output.exists():
        write(output, plan(folder))
    else:
        assert read(output) == plan(folder)
