"""Generate the four editable resume variants and matching PDFs."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / "profile/profile.json").read_text())
VARIANTS = json.loads((ROOT / "profile/resume-variants.json").read_text())
OUTPUT = ROOT / "resumes"


def configure(document):
    section = document.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = section.bottom_margin = Inches(0.62)
    section.left_margin = section.right_margin = Inches(0.74)
    for name, size, before, after in (
        ("Normal", 11, 0, 3),
        ("Title", 22, 0, 2),
        ("Heading 1", 13, 9, 3),
        ("Heading 2", 11, 5, 1),
        ("List Bullet", 11, 0, 2),
    ):
        style = document.styles[name]
        style.font.name = "Liberation Serif"
        fonts = style.element.rPr.rFonts
        for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn(f"w:{attr}"), None)
        for attribution in ("eastAsia", "cs"):
            fonts.set(qn(f"w:{attribution}"), "Liberation Serif")
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string("151D24")
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.07
        style.paragraph_format.widow_control = True
    document.styles["Heading 1"].font.bold = True
    document.styles["Heading 2"].font.bold = True
    title = document.styles["Title"]
    for border in title.element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    numbering = document.part.numbering_part.element
    for level in numbering.xpath(".//w:lvl[w:numFmt/@w:val='bullet']"):
        level.find(qn("w:lvlText")).set(qn("w:val"), "•")
        for font in level.findall(f"{qn('w:rPr')}/{qn('w:rFonts')}"):
            for attribute in ("ascii", "hAnsi", "cs"):
                font.set(qn(f"w:{attribute}"), "Liberation Serif")
    document.core_properties.author = PROFILE["name"]


def add_role(document, role, allowed=None, compact=False):
    date = role["dates"].replace("–", " - ")
    title = f'{role["org"]} / {role["role"]}'
    if date:
        title += f' ({date})'
    if not compact:
        document.add_heading(title, level=2)
    else:
        p = document.add_paragraph()
        p.add_run(title).bold = True
        if role["kind"] == "Contract":
            p.add_run(" / Contract")
        p.paragraph_format.keep_with_next = bool(role["bullets"])
    if role["id"] == "lodex":
        document.add_paragraph(PROFILE["founding"])
    elif role["kind"].startswith("Contract") and not compact:
        document.add_paragraph(role["kind"])
    selected = [bullet["text"] for bullet in role["bullets"] if allowed is None or bullet.get("id") in allowed]
    if compact and selected:
        document.add_paragraph(" ".join(selected))
    else:
        for statement in selected:
            document.add_paragraph(statement, style="List Bullet")


def make_resume(variant):
    p = PROFILE
    document = Document()
    configure(document)
    document.core_properties.title = f'{p["name"]} - {variant["title"]}'
    document.add_paragraph(p["name"], style="Title")
    subtitle = document.add_paragraph()
    subtitle.add_run(variant["title"]).bold = True
    document.add_paragraph(f'{p["location"]}, {p["phone"]}, {p["email"]}')
    document.add_paragraph(f'{p["github"].removeprefix("https://")}, {p["linkedin"].removeprefix("https://www.")}')
    document.add_heading("Professional Summary", level=1)
    document.add_paragraph(variant["summary"])
    document.add_heading("Technical Skills", level=1)
    for key in variant["skills"]:
        row = document.add_paragraph()
        row.add_run(f"{key}. ").bold = True
        row.add_run(p["skills"][key])
    document.add_heading("Professional Experience", level=1)
    for role in p["experience"][:4]:
        add_role(document, role, variant["lodex"] if role["id"] == "lodex" else None)
    continuation = document.add_heading("Professional Experience, Continued", level=1)
    continuation.paragraph_format.page_break_before = True
    for role in p["experience"][4:]:
        add_role(document, role, compact=True)
    document.add_heading("Education and Publications", level=1)
    for entry in p["education"]:
        document.add_paragraph(f'{entry["degree"]}, {entry["school"]}, {entry["year"]}')
    document.add_paragraph(p["publication"])
    output = OUTPUT / f'giorgiy-shepov-{variant["slug"]}.docx'
    document.save(output)
    return output


def main():
    OUTPUT.mkdir(exist_ok=True)
    paths = [make_resume(variant) for variant in VARIANTS]
    with tempfile.TemporaryDirectory(prefix="resume-office-") as temp:
        subprocess.run(
            [os.environ.get("SOFFICE", "soffice"), f"-env:UserInstallation={Path(temp).as_uri()}",
             "--headless", "--convert-to", "pdf", "--outdir", str(OUTPUT), *map(str, paths)],
            check=True,
        )
    for path in paths:
        if not path.with_suffix(".pdf").is_file():
            raise RuntimeError(f"Missing PDF for {path.name}")


if __name__ == "__main__":
    main()
