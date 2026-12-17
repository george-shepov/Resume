"""Check the Pages manifest, links, contact fields, and resume reading order."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as XML
from zipfile import ZipFile

from build_site import PROFILE, ROOT, SITE, VARIANTS, filename

EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE = re.compile(r"(?<!\d)(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)")
LINKEDIN = re.compile(r"linkedin\.com/in/[a-zA-Z0-9_-]+", re.I)
SECRETS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(?:ghp_|github_pat_|sk_live_|rk_live_|xox[baprs]-)[A-Za-z0-9_-]{16,}"),
    re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
]
NAMESPACE = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


class SiteLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.downloads = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "id" in attributes:
            assert attributes["id"] not in self.ids, f'Duplicate ID {attributes["id"]}'
            self.ids.add(attributes["id"])
        for attribute in ("href", "src"):
            if attribute in attributes:
                self.links.append(attributes[attribute])
        if tag == "a" and "download" in attributes:
            self.downloads.append(attributes["href"])


def check_privacy(text, path):
    assert set(EMAIL.findall(text)) <= {PROFILE["email"]}, f"Unexpected email in {path}"
    assert set(PHONE.findall(text)) <= {PROFILE["phone"]}, f"Unexpected phone in {path}"
    assert set(LINKEDIN.findall(text)) <= {"linkedin.com/in/giorgiy-shepov"}, f"Unexpected LinkedIn URL in {path}"
    for pattern in SECRETS:
        assert not pattern.search(text), f"Secret signature found in {path}"


def docx_text(path):
    with ZipFile(path) as document:
        files = document.namelist()
        assert not any(p.startswith(("word/media/", "word/embeddings/")) for p in files), path
        xml = XML.fromstring(document.read("word/document.xml"))
    assert not xml.findall(".//w:tbl", NAMESPACE), path
    assert not xml.findall(".//w:txbxContent", NAMESPACE), path
    return "\n".join("".join(t.text or "" for t in row.findall(".//w:t", NAMESPACE))
                     for row in xml.findall(".//w:p", NAMESPACE))


def normalize(text):
    return " ".join(text.replace("•", "").split())


def check_resumes():
    for variant in VARIANTS:
        pdf_path = SITE / "resumes" / filename(variant, "pdf")
        docx_path = SITE / "resumes" / filename(variant, "docx")
        pdf = subprocess.check_output(["pdftotext", str(pdf_path), "-"], text=True)
        docx = docx_text(docx_path)
        assert sum(bool(page.strip()) for page in pdf.split("\f")) == 2, pdf_path
        assert len(pdf.split("\f")) == 3, pdf_path
        assert normalize(pdf) == normalize(docx), f"PDF reading order differs from DOCX: {pdf_path}"
        for source, path in [(pdf, pdf_path), (docx, docx_path)]:
            text = normalize(source)
            check_privacy(text, path)
            assert text.startswith(f'{PROFILE["name"]} {variant["title"]}'), path
            for item in (PROFILE["email"], PROFILE["phone"], PROFILE["location"], "Technical Skills", "Professional Experience", "Education and Publications"):
                assert item in text, f"Missing {item} in {path}"
            roles = [f'{role["org"]} / {role["role"]}' + (f' ({role["dates"].replace("–", " - ")})' if role["dates"] else "") for role in PROFILE["experience"]]
            assert all(role in text for role in roles), f"Date or role drift in {path}"
            order = [text.index(role) for role in roles]
            assert order == sorted(order), f"Career order drift in {path}"


def main():
    downloads = {f"resumes/{filename(variant, extension)}" for variant in VARIANTS for extension in ("pdf", "docx")}
    text_assets = {"index.html", ".nojekyll", "site-release.json", "styles.css", "script.js"}
    expected = text_assets | {"site-release.json", "assets/giorgiy-shepov-headshot.jpg", "assets/giorgiy-shepov-portrait.webp"} | downloads
    expected |= {book["cover"] for book in PROFILE["publications"]}
    diplomas = {item["diploma"] for item in PROFILE["education"] if item.get("diploma")}
    expected |= diplomas
    actual = {path.relative_to(SITE).as_posix() for path in SITE.rglob("*") if path.is_file()}
    assert actual == expected, f"Public file list differs: {actual ^ expected}"
    homepage = (SITE / "index.html").read_text()
    release = json.loads((SITE / "site-release.json").read_text())
    assert re.fullmatch(r"[0-9a-f]{40}", release["commit"]), "Invalid release commit"
    assert release["publicUrl"] == "https://giorgiy.org"
    assert release["site"] == "giorgiy-resume"
    assert "{{" not in homepage
    for book in PROFILE["publications"]:
        assert book["title"] in homepage, f"Missing publication: {book['title']}"
        assert f'src="{book["cover"]}"' in homepage, f"Missing cover: {book['title']}"
        cover_bytes = (SITE / book["cover"]).read_bytes()
        assert cover_bytes[:4] == b"RIFF" and cover_bytes[8:12] == b"WEBP", book["cover"]
        assert book["url"] in homepage, f"Missing Amazon link: {book['title']}"
        assert book["date"] in homepage, f"Missing publication date: {book['title']}"
        if book["subtitle"]:
            assert book["subtitle"] in homepage, f"Missing publication subtitle: {book['title']}"
    for diploma in diplomas:
        assert f'src="{diploma}"' in homepage and f'href="{diploma}"' in homepage, diploma
        image_bytes = (SITE / diploma).read_bytes()
        assert image_bytes[:4] == b"RIFF" and image_bytes[8:12] == b"WEBP", diploma
    parser = SiteLinks()
    parser.feed(homepage)
    assert set(parser.downloads) == downloads and len(parser.downloads) == len(downloads)
    for link in parser.links:
        url = urlsplit(link)
        if url.scheme:
            assert url.scheme in {"https", "mailto", "tel"}, link
        else:
            target = unquote(url.path)
            assert not target or target in actual, link
            assert not url.fragment or url.fragment in parser.ids, link
    for file in [*(SITE / name for name in text_assets), *ROOT.glob("*.md"), *(ROOT / "profile").glob("*")]:
        check_privacy(file.read_text(), file.relative_to(ROOT))
    check_resumes()
    print(f"Validated {len(actual)} public files, {len(downloads)} downloads, relative links, and all resume text and dates")


if __name__ == "__main__":
    main()
