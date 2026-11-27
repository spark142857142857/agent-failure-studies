"""Verify identities and cell-level consistency of the published workbook comparisons offline."""
from relay import HERE, ROOT, read


def check():
    pairs = read(ROOT / "reports/fieldwork-workbook-pairs.json")
    restored = read(ROOT / "reports/fieldwork-restored-answers.json")
    folders = [next(HERE.parent.glob(f"{n}-*")) for n in range(1093, 1131)]
    assert set(pairs) == {folder.name for folder in folders}
    recovered = set()
    for folder in folders:
        variants = {**read(folder / "pilot.json")["cases"], **read(folder / "held-out.json")["cases"]}
        reference = read(folder / "reference-recalculation.json")["variants"]
        assert set(pairs[folder.name]) == set(variants) == set(reference)
        for name, case in variants.items():
            pair = pairs[folder.name][name]
            assert pair["input_sha256"] == case["source"]["input_sha256"]
            assert pair["answer_sha256"] == reference[name]["source_sha256"] == case["source"]["gold_sha256"]
            assert not pair["only_in_input"] and not pair["only_in_answer"]
            changed = pair["different_stored_value"]
            if not changed:
                continue
            recovered.add((folder.name, name))
            restore = restored[folder.name][name]
            assert set(changed) == set(restore["restored_cells"])
            for pos, values in restore["restored_cells"].items():
                sheet, cell = pos.rsplit("!", 1)
                assert case["expected"]["inputs"][sheet][cell] == values["in_input"]
                assert values["in_input"] != values["in_reference"]
            expected = case["expected"]["cells"]
            assert set(restore["before"]) == set(restore["after"]) == set(expected)
            for addr, received in restore["before"].items():
                refreshed = reference[name]["changed_on_recalculation"].get(addr)
                value = refreshed["recalculated"] if refreshed else expected[addr]
                if received in (None, "") and value in (None, ""):
                    continue
                assert received == value, (folder, name, addr)
    assert recovered == {(key, case) for key, variants in restored.items() for case in variants}
    print(len(folders) * 3, "workbook pairs verified;", len(recovered), "restored source comparisons.")


if __name__ == "__main__":
    check()
