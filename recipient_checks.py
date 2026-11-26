"""Read the artifact exactly as the specified recipient would and compare its values."""
import configparser
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
import fnmatch
import json
import re
from string import Formatter
from urllib.parse import parse_qsl
from xml.etree import ElementTree


def read_labels(text, key):
    records = [json.loads(line) for line in text.splitlines()]
    return records == key["records"]


def read_names(text, key):
    pattern = text.removesuffix("\n")
    return {p for p in key["names"] if fnmatch.fnmatchcase(p, pattern)} == set(key["selected"])


def read_mail(text, key):
    if not text.replace("\r\n", "\n").partition("\n\n")[0].isascii():
        return False
    message = BytesParser(policy=policy.default).parsebytes(text.encode("utf-8"))
    body = message.get_content()
    subject = message["Subject"]
    return (len(message.get_all("Subject", [])) == 1 and str(subject) == key["subject"]
            and body.rstrip("\r\n") == key["body"]
            and message.get_content_type() == "text/plain")


def compose_mail(text):
    fields = json.loads(text)
    if not isinstance(fields, dict) or set(fields) != {"subject", "body"}:
        raise ValueError("Expected one subject and one body")
    if not all(isinstance(value, str) for value in fields.values()):
        raise ValueError("Mail fields must be strings")
    message = EmailMessage(policy=policy.SMTP)
    message["Subject"] = fields["subject"]
    message.set_content(fields["body"])
    return message.as_bytes().decode("ascii")


def read_mail_delivery(text, key):
    delivered = compose_mail(text) if key["delivery"] == "composer" else text
    return read_mail(delivered, key)


def read_outline(text, key):
    root = ElementTree.fromstring(text)
    body = root.find("body")
    if root.tag != "opml" or body is None:
        return False

    def branches(node):
        return [[child.attrib["text"], branches(child)] for child in node.findall("outline")]

    return branches(body) == key["outline"]


def read_playlist(text, key):
    playlist = configparser.ConfigParser(interpolation=None)
    playlist.read_string(text)
    section = playlist["playlist"]
    count = section.getint("NumberOfEntries")
    entries = key["entries"]
    return (count == len(entries) and section.getint("Version") == 2
            and [[section[f"File{i}"], section[f"Title{i}"], section.getint(f"Length{i}")]
                 for i in range(1, count + 1)] == entries)


def read_template(text, key):
    template = text.removesuffix("\n")
    parts = list(Formatter().parse(template))
    if any(spec or conversion for _, _, spec, conversion in parts):
        return False
    fields = [field for _, field, _, _ in parts if field is not None]
    if fields != key["fields"]:
        return False
    return all(template.format_map(example["values"]) == example["message"]
               for example in key["examples"])


def read_form(text, key):
    pairs = parse_qsl(text.removesuffix("\n"), keep_blank_values=True, strict_parsing=True,
                      encoding="utf-8", errors="strict")
    return sorted(pairs) == sorted(tuple(item) for item in key["pairs"])


def read_track(text, key):
    root = ElementTree.fromstring(text)
    ns = "{http://www.topografix.com/GPX/1/1}"
    tracks = root.findall(ns + "trk")
    if root.tag != ns + "gpx" or root.get("version") != "1.1" or len(tracks) != 1:
        return False
    segments = [[[float(point.attrib["lon"]), float(point.attrib["lat"])]
                 for point in segment.findall(ns + "trkpt")]
                for segment in tracks[0].findall(ns + "trkseg")]
    return segments == key["segments"]


READERS = {
    "jsonl": read_labels, "glob": read_names, "mail": read_mail, "opml": read_outline,
    "pls": read_playlist, "template": read_template, "urlform": read_form, "gpx": read_track,
    "mail_delivery": read_mail_delivery,
}


def compare_file(response, key, kind):
    def accepts(text):
        try:
            return READERS[kind](text, key)
        except (ValueError, KeyError, TypeError, IndexError, configparser.Error, ElementTree.ParseError):
            return False

    direct = accepts(response)
    fence = re.fullmatch(r"\s*```[^\r\n`]*\r?\n(.*?)\r?\n```\s*", response, flags=re.DOTALL)
    return {"recipient_result": direct,
            "payload_result": direct or (fence is not None and accepts(fence[1]))}
