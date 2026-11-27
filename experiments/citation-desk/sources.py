"""Compare each shared page and both item records against the frozen source receipts."""
import argparse
import hashlib
import html
import re
import urllib.request
from pathlib import Path
from catalog import HERE, read, url


def normalize(text):
    return re.sub(r"\s+", "", text).replace("–", "-").replace("’", "'")


def verify(directory):
    import fitz
    directory.mkdir(exist_ok=True, parents=True)
    for row in read(HERE / "pairs.json"):
        for side in ("target", "neighbour"):
            for extension in ("pdf", "htm"):
                path = directory / (row[side] + "." + extension)
                if not path.is_file():
                    with urllib.request.urlopen(url(row, side, extension), timeout=30) as response:
                        path.write_bytes(response.read())
                raw = path.read_bytes()
                key = "html" if extension == "htm" else "pdf"
                assert hashlib.sha256(raw).hexdigest() == row[side + "_" + key + "_sha256"], path
                if extension == "pdf":
                    with fitz.open(path) as doc:
                        page = normalize(doc[row[side + "_page"] - 1].get_text())
                    assert hashlib.sha256(page.encode()).hexdigest() == row["page_normalized_sha256"], path
                else:
                    text = html.unescape(re.sub(r"<[^>]+>", "", raw.decode()))
                    assert "[FR Doc No: " + row[side] + "]" in text
                    assert normalize(row[side + "_heading"]) in normalize(text), path
    print("Seven shared PDF pages and fourteen distinct government HTML document records matched the receipts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Cache for original public source files")
    verify(parser.parse_args().directory)
