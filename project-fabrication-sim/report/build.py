#!/usr/bin/env python3
"""Build a two-column IEEE-style .docx from a markdown manuscript, and a PDF.

Run with ``uv run python report/build.py <manuscript.md> --out <output.docx>``.
The PDF export needs LibreOffice (``soffice``) on PATH; the page count uses pypdf.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

CANONICAL_SECTIONS = [
    ("A", "Theory", re.compile(r"\btheor(?:y|etical)\b", re.IGNORECASE)),
    ("B", "Application", re.compile(r"\bapplication\b", re.IGNORECASE)),
    ("C", "Model", re.compile(r"\bmodels?\b", re.IGNORECASE)),
    ("D", "Methods", re.compile(r"\bmethods?\b", re.IGNORECASE)),
    ("E", "Results", re.compile(r"\bresults?\b", re.IGNORECASE)),
    ("F", "References", re.compile(r"\breferences?\b|\bbibliography\b", re.IGNORECASE)),
]
SECTION_ORDER = {letter: i for i, (letter, _, _) in enumerate(CANONICAL_SECTIONS)}

TABLE_CAPTION_RE = re.compile(
    r"^\*{0,2}(TABLE|Table)\s+([IVXLC0-9]+)[.:]?\*{0,2}\s*(.*)$"
)
REFERENCE_RE = re.compile(r"^\[\d+\]\s+")
IMAGE_RE = re.compile(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$")
INLINE_RE = re.compile(
    r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+`|\$[^$]+\$|_\{[^{}]+\}|\^\{[^{}]+\})"
)

ALIGNMENTS = {
    "left": WD_ALIGN_PARAGRAPH.LEFT,
    "center": WD_ALIGN_PARAGRAPH.CENTER,
    "right": WD_ALIGN_PARAGRAPH.RIGHT,
    "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
}

LATEX_SYMBOLS = {
    r"\Delta": "Δ",
    r"\delta": "δ",
    r"\alpha": "α",
    r"\beta": "β",
    r"\gamma": "γ",
    r"\Gamma": "Γ",
    r"\lambda": "λ",
    r"\mu": "μ",
    r"\sigma": "σ",
    r"\theta": "θ",
    r"\tau": "τ",
    r"\pi": "π",
    r"\times": "×",
    r"\cdot": "·",
    r"\approx": "≈",
    r"\pm": "±",
    r"\le": "≤",
    r"\leq": "≤",
    r"\ge": "≥",
    r"\geq": "≥",
    r"\infty": "∞",
    r"\partial": "∂",
    r"\propto": "∝",
    r"\rightarrow": "→",
    r"\sum": "∑",
    r"\int": "∫",
}


class BuildError(ValueError):
    pass


def load_style(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def body_alignment(style: dict):
    name = style.get("paragraph", {}).get("body_alignment", "left").lower()
    if name not in ALIGNMENTS:
        raise BuildError(
            f"unknown paragraph.body_alignment {name!r}; use one of "
            f"{', '.join(sorted(ALIGNMENTS))}"
        )
    return ALIGNMENTS[name]


def set_run_font(run, name: str) -> None:
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), name)


def parse_front_matter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        raise BuildError("front matter starts with --- but has no closing ---")
    meta: dict[str, str] = {}
    key = None
    mode = None
    buffer: list[str] = []
    for line in lines[1:end]:
        m = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$", line)
        if m:
            if key is not None:
                meta[key] = " ".join(buffer).strip() if mode != "|" else "\n".join(buffer).strip()
            key = m.group(1).lower()
            value = m.group(2).strip()
            if value in (">", ">-", "|", "|-"):
                mode = value[0]
                buffer = []
            else:
                meta[key] = value.strip("\"'")
                key = None
                mode = None
                buffer = []
        elif key is not None and line[:1] in (" ", "\t"):
            buffer.append(line.strip())
        else:
            if key is not None:
                meta[key] = " ".join(buffer).strip() if mode != "|" else "\n".join(buffer).strip()
                key = None
                mode = None
                buffer = []
    if key is not None:
        meta[key] = " ".join(buffer).strip() if mode != "|" else "\n".join(buffer).strip()
    return meta, "\n".join(lines[end + 1 :])


def is_block_start(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True
    if re.match(r"^#{1,6}\s+", stripped):
        return True
    if stripped.startswith("$$") or stripped.startswith("|"):
        return True
    if IMAGE_RE.match(stripped):
        return True
    if re.match(r"^\s*[-*+]\s+", line):
        return True
    if re.match(r"^\s*\d+[.)]\s+", line):
        return True
    if REFERENCE_RE.match(stripped):
        return True
    return False


def parse_markdown(text: str) -> tuple[dict, list[dict]]:
    meta, body = parse_front_matter(text)
    lines = body.splitlines()
    blocks: list[dict] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped in ("---", "***", "___"):
            i += 1
            continue
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*$", stripped)
        if heading:
            blocks.append(
                {"type": "heading", "level": len(heading.group(1)), "text": heading.group(2).strip()}
            )
            i += 1
            continue
        if stripped.startswith("$$"):
            content = stripped[2:]
            if "$$" in content:
                before, _, _ = content.partition("$$")
                blocks.append({"type": "equation", "text": before.strip()})
                i += 1
                continue
            parts = [content] if content.strip() else []
            i += 1
            while i < len(lines) and "$$" not in lines[i]:
                parts.append(lines[i].strip())
                i += 1
            if i < len(lines):
                before = lines[i].split("$$", 1)[0]
                if before.strip():
                    parts.append(before.strip())
                i += 1
            blocks.append({"type": "equation", "text": " ".join(parts).strip()})
            continue
        if stripped.startswith("|"):
            rows: list[list[str]] = []
            aligns: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                raw = lines[i].strip().strip("|")
                cells = [c.strip() for c in raw.split("|")]
                if all(
                    re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) for c in cells
                ):
                    if not aligns:
                        aligns = [
                            "center"
                            if c.startswith(":") and c.endswith(":")
                            else "right"
                            if c.endswith(":")
                            else "left"
                            for c in cells
                        ]
                    i += 1
                    continue
                rows.append(cells)
                i += 1
            caption = None
            if blocks and blocks[-1]["type"] == "paragraph":
                if TABLE_CAPTION_RE.match(blocks[-1]["text"]):
                    caption = blocks.pop()["text"]
            blocks.append(
                {"type": "table", "rows": rows, "aligns": aligns, "caption": caption}
            )
            continue
        image = IMAGE_RE.match(stripped)
        if image:
            blocks.append({"type": "image", "alt": image.group(1), "src": image.group(2)})
            i += 1
            continue
        if re.match(r"^\s*[-*+]\s+", line):
            blocks.append(
                {"type": "bullet", "text": re.sub(r"^\s*[-*+]\s+", "", line).strip()}
            )
            i += 1
            continue
        if re.match(r"^\s*\d+[.)]\s+", line):
            blocks.append(
                {"type": "numbered", "text": re.sub(r"^\s*\d+[.)]\s+", "", line).strip()}
            )
            i += 1
            continue

        para_lines = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip() and not is_block_start(lines[i]):
            para_lines.append(lines[i].strip())
            i += 1
        blocks.append({"type": "paragraph", "text": " ".join(para_lines)})
    return meta, blocks


def strip_heading_label(raw: str) -> tuple[str | None, str]:
    m = re.match(r"^(?:([IVXLC]+)|([A-Za-z]))[\.\)]\s+(.*)$", raw.strip())
    if not m:
        return None, raw.strip()
    explicit = m.group(2)
    if explicit is not None:
        explicit = explicit.upper()
    name = m.group(3).strip()
    return explicit, name


def canonical_letter(name: str) -> str | None:
    for letter, _, pattern in CANONICAL_SECTIONS:
        if pattern.search(name):
            return letter
    return None


def normalize_headings(blocks: list[dict]) -> None:
    used: set[str] = set()
    top_headings: list[dict] = []
    next_roman = 0
    for block in blocks:
        if block["type"] != "heading" or block["level"] > 2:
            continue
        explicit, name = strip_heading_label(block["text"])
        canon = canonical_letter(name)
        if canon:
            label = canon
        elif explicit and explicit not in used:
            label = explicit
        else:
            while True:
                label = chr(ord("A") + next_roman)
                next_roman += 1
                if label not in used:
                    break
        if label in used:
            raise BuildError(
                f"duplicate top-level section letter {label} for heading '{block['text']}'"
            )
        used.add(label)
        block["section_letter"] = label
        block["canonical"] = canon
        block["display_text"] = f"{label}. {name}"
        top_headings.append(block)

    canonical_letters = [b["section_letter"] for b in top_headings if b.get("canonical")]
    if canonical_letters != sorted(canonical_letters, key=SECTION_ORDER.__getitem__):
        raise BuildError(
            "IEEE section order is A Theory, B Application, C Model, D Methods, "
            f"E Results, F References; found {canonical_letters}"
        )


def extract_title_block(meta: dict, blocks: list[dict]) -> dict:
    title = meta.get("title")
    authors = meta.get("authors")
    affiliation = meta.get("affiliation")
    abstract = meta.get("abstract")
    keywords = meta.get("keywords")

    if blocks and blocks[0]["type"] == "heading" and blocks[0]["level"] == 1:
        if not title:
            title = blocks.pop(0)["text"]
        else:
            blocks.pop(0)

    remaining: list[dict] = []
    i = 0
    while i < len(blocks):
        block = blocks[i]
        if block["type"] == "heading":
            _, name = strip_heading_label(block["text"])
            low = name.lower().strip(" .:")
            if low == "abstract" or low == "keywords" or low == "index terms":
                i += 1
                collected: list[dict] = []
                while i < len(blocks) and blocks[i]["type"] != "heading":
                    collected.append(blocks[i])
                    i += 1
                text = " ".join(
                    b["text"]
                    for b in collected
                    if b["type"] == "paragraph" and b["text"].strip()
                ).strip()
                if low == "abstract":
                    abstract = abstract or text
                else:
                    keywords = keywords or text
                continue
        remaining.append(block)
        i += 1
    blocks[:] = remaining

    cleaned: list[dict] = []
    for block in blocks:
        if block["type"] == "paragraph":
            m_author = re.match(
                r"^\*{0,2}Authors?\*{0,2}\s*[:.]\s*(.+)$", block["text"], re.IGNORECASE
            )
            m_aff = re.match(
                r"^\*{0,2}Affiliation\*{0,2}\s*[:.]\s*(.+)$", block["text"], re.IGNORECASE
            )
            if m_author and not authors:
                authors = m_author.group(1).strip()
                continue
            if m_aff and not affiliation:
                affiliation = m_aff.group(1).strip()
                continue
            m_abs = re.match(r"^\*{0,2}Abstract\*{0,2}\s*[:.]\s*(.+)$", block["text"], re.IGNORECASE)
            if m_abs and not abstract:
                abstract = m_abs.group(1).strip()
                continue
        cleaned.append(block)
    blocks[:] = cleaned
    return {
        "title": title,
        "authors": authors,
        "affiliation": affiliation,
        "abstract": abstract,
        "keywords": keywords,
    }


def read_braced(expr: str, i: int) -> tuple[str, int]:
    depth = 0
    start = i + 1
    while i < len(expr):
        if expr[i] == "{":
            depth += 1
        elif expr[i] == "}":
            depth -= 1
            if depth == 0:
                return expr[start:i], i + 1
        i += 1
    return expr[start:], len(expr)


def read_math_arg(expr: str, i: int) -> tuple[str, int]:
    while i < len(expr) and expr[i].isspace():
        i += 1
    if i < len(expr) and expr[i] == "{":
        return read_braced(expr, i)
    if i < len(expr):
        return expr[i], i + 1
    return "", i


def parse_math_runs(expr: str, sup: bool = False, sub: bool = False) -> list[tuple[str, bool, bool]]:
    out: list[tuple[str, bool, bool]] = []
    buf = ""

    def flush() -> None:
        nonlocal buf
        if buf:
            out.append((buf, sup, sub))
            buf = ""

    i = 0
    while i < len(expr):
        c = expr[i]
        if c == "\\":
            j = i + 1
            while j < len(expr) and expr[j].isalpha():
                j += 1
            if j == i + 1:
                nxt = expr[i + 1] if i + 1 < len(expr) else ""
                if nxt in "{}%$#_&":
                    flush()
                    out.append((nxt, sup, sub))
                i += 2
                continue
            cmd = expr[i:j]
            if cmd == r"\frac":
                a, i2 = read_math_arg(expr, j)
                b, i2 = read_math_arg(expr, i2)
                flush()
                out.append(("(", sup, sub))
                out.extend(parse_math_runs(a, sup, sub))
                out.append((")/(", sup, sub))
                out.extend(parse_math_runs(b, sup, sub))
                out.append((")", sup, sub))
                i = i2
                continue
            if cmd == r"\sqrt":
                a, i2 = read_math_arg(expr, j)
                flush()
                out.append(("√(", sup, sub))
                out.extend(parse_math_runs(a, sup, sub))
                out.append((")", sup, sub))
                i = i2
                continue
            if cmd in (r"\left", r"\right", r"\quad", r"\qquad"):
                i = j
                continue
            symbol = LATEX_SYMBOLS.get(cmd)
            flush()
            if symbol is not None:
                out.append((symbol, sup, sub))
            else:
                out.append((cmd[1:], sup, sub))
            i = j
            continue
        if c in "^_":
            flush()
            arg, i2 = read_math_arg(expr, i + 1)
            out.extend(
                parse_math_runs(
                    arg,
                    sup=sup or c == "^",
                    sub=sub or c == "_",
                )
            )
            i = i2
            continue
        if c in "{}":
            i += 1
            continue
        buf += c
        i += 1
    flush()
    return out


def add_math_runs(paragraph, expr: str, style: dict, bold: bool = False) -> None:
    font = style["fonts"]["math"]
    size = style["sizes_pt"]["body"]
    for text, sup, sub in parse_math_runs(expr):
        if not text:
            continue
        run = paragraph.add_run(text)
        set_run_font(run, font)
        run.font.size = Pt(size)
        run.italic = True
        run.bold = bold
        if sup:
            run.font.superscript = True
        if sub:
            run.font.subscript = True


def add_inline(
    paragraph,
    text: str,
    style: dict,
    size: float | None = None,
    bold: bool = False,
    italic: bool = False,
    font: str | None = None,
) -> None:
    base_font = font or style["fonts"]["body"]
    base_size = size if size is not None else style["sizes_pt"]["body"]
    pos = 0
    for match in INLINE_RE.finditer(text):
        if match.start() > pos:
            run = paragraph.add_run(text[pos : match.start()])
            set_run_font(run, base_font)
            run.font.size = Pt(base_size)
            run.bold = bold
            run.italic = italic
        token = match.group(0)
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            add_inline(
                paragraph,
                token[2:-2],
                style,
                size=base_size,
                bold=True,
                italic=italic,
                font=base_font,
            )
        elif token.startswith("*") and token.endswith("*") and len(token) > 2:
            add_inline(
                paragraph,
                token[1:-1],
                style,
                size=base_size,
                bold=bold,
                italic=True,
                font=base_font,
            )
        elif token.startswith("`") and token.endswith("`"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, style["fonts"]["code"])
            run.font.size = Pt(style["sizes_pt"]["code"])
            run.bold = bold
            run.italic = italic
        elif token.startswith("$") and token.endswith("$"):
            add_math_runs(paragraph, token[1:-1], style, bold=bold)
        elif token.startswith("_{") and token.endswith("}"):
            run = paragraph.add_run(token[2:-1])
            set_run_font(run, base_font)
            run.font.size = Pt(base_size)
            run.bold = bold
            run.italic = italic
            run.font.subscript = True
        elif token.startswith("^{") and token.endswith("}"):
            run = paragraph.add_run(token[2:-1])
            set_run_font(run, base_font)
            run.font.size = Pt(base_size)
            run.bold = bold
            run.italic = italic
            run.font.superscript = True
        pos = match.end()
    if pos < len(text):
        run = paragraph.add_run(text[pos:])
        set_run_font(run, base_font)
        run.font.size = Pt(base_size)
        run.bold = bold
        run.italic = italic


def set_columns(section, count: int, gap_twips: int) -> None:
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.insert_element_before(
            cols,
            "w:formProt",
            "w:vAlign",
            "w:noEndnote",
            "w:titlePg",
            "w:textDirection",
            "w:bidi",
            "w:rtlGutter",
            "w:docGrid",
            "w:printerSettings",
            "w:sectPrChange",
        )
    cols.set(qn("w:num"), str(count))
    cols.set(qn("w:space"), str(gap_twips))
    cols.set(qn("w:equalWidth"), "1")


def configure_section(section, style: dict, columns: int) -> None:
    page = style["page"]
    section.page_width = Inches(page["width_in"])
    section.page_height = Inches(page["height_in"])
    section.top_margin = Inches(page["top_in"])
    section.bottom_margin = Inches(page["bottom_in"])
    section.left_margin = Inches(page["left_in"])
    section.right_margin = Inches(page["right_in"])
    section.header_distance = Inches(0.3)
    section.footer_distance = Inches(0.3)
    gap_twips = int(round(style["columns"]["gap_in"] * 1440))
    set_columns(section, columns, gap_twips)


def add_heading(paragraph, text: str, style: dict, level: int) -> None:
    p = paragraph
    p.paragraph_format.space_before = Pt(10 if level == 0 else 6)
    p.paragraph_format.space_after = Pt(3 if level == 0 else 2)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.0
    if level == 0:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        set_run_font(run, style["fonts"]["body"])
        run.font.size = Pt(style["sizes_pt"]["section"])
        run.bold = False
        run.italic = False
        run.font.small_caps = True
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_inline(
            p,
            text,
            style,
            size=style["sizes_pt"]["section"],
            italic=True,
        )


def set_cell_margins(cell, top: int = 15, bottom: int = 15, left: int = 30, right: int = 30) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = tcPr.find(qn("w:tcMar"))
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.insert_element_before(
            tcMar,
            "w:textDirection",
            "w:tcFitText",
            "w:vAlign",
            "w:hideMark",
            "w:headers",
            "w:cellIns",
            "w:cellDel",
            "w:cellMerge",
            "w:tcPrChange",
        )
    for name, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = tcMar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tcMar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_border(cell, **edges) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.insert_element_before(
            tcBorders,
            "w:shd",
            "w:noWrap",
            "w:tcMar",
            "w:textDirection",
            "w:tcFitText",
            "w:vAlign",
            "w:hideMark",
            "w:headers",
            "w:cellIns",
            "w:cellDel",
            "w:cellMerge",
            "w:tcPrChange",
        )
    for edge, spec in edges.items():
        node = tcBorders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            tcBorders.append(node)
        node.set(qn("w:val"), spec.get("val", "single"))
        node.set(qn("w:sz"), str(spec.get("sz", 4)))
        node.set(qn("w:space"), str(spec.get("space", 0)))
        node.set(qn("w:color"), spec.get("color", "000000"))


def clear_table_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "nil")
        borders.append(node)
    tblPr.insert_element_before(
        borders,
        "w:shd",
        "w:tblLayout",
        "w:tblCellMar",
        "w:tblLook",
        "w:tblCaption",
        "w:tblDescription",
    )


def add_table_caption(doc, caption: str, style: dict) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.0
    m = TABLE_CAPTION_RE.match(caption)
    size = style["sizes_pt"]["caption"]
    if m:
        label = f"{m.group(1).upper()} {m.group(2)}"
        title = m.group(3).strip()
        run = p.add_run(label)
        set_run_font(run, style["fonts"]["body"])
        run.font.size = Pt(size)
        run.bold = True
        run.font.small_caps = True
        if title:
            run.add_break()
            run2 = p.add_run(title)
            set_run_font(run2, style["fonts"]["body"])
            run2.font.size = Pt(size)
            run2.font.small_caps = True
    else:
        add_inline(p, caption, style, size=size)


def add_table(doc, block: dict, style: dict) -> None:
    rows = block.get("rows") or []
    if not rows:
        return
    caption = block.get("caption")
    if caption:
        add_table_caption(doc, caption, style)
    ncols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    clear_table_borders(table)
    style_col = style["columns"]
    usable = style["page"]["width_in"] - style["page"]["left_in"] - style["page"]["right_in"]
    content_width = (usable - style_col["gap_in"]) / style_col["count"]
    visible_rows = [
        [re.sub(r"\*\*|\*|`|\$|_\{|\^\{|\}", "", c).strip() for c in row]
        for row in rows
    ]
    lengths = []
    token_lengths = []
    for c_idx in range(ncols):
        longest = max(
            (len(r[c_idx]) for r in visible_rows if c_idx < len(r)),
            default=1,
        )
        lengths.append(max(longest, 4))
        longest_token = max(
            (
                len(token)
                for r in visible_rows
                if c_idx < len(r)
                for token in re.split(r"[ \t]+", r[c_idx])
                if token
            ),
            default=1,
        )
        token_lengths.append(max(longest_token, 4))
    # At 8 pt Times New Roman, a character is about 0.057 in wide. Add cell padding.
    char_in = 0.057
    pad_in = 0.06
    desired = [length * char_in + pad_in for length in lengths]
    total_desired = sum(desired)
    if total_desired <= content_width:
        widths_in = [content_width * (width / total_desired) for width in desired]
    else:
        # No column is narrower than its longest unbreakable token; any space left
        # over goes to the columns whose full cells still need more room.
        minimum = [length * char_in + pad_in for length in token_lengths]
        minimum_total = sum(minimum)
        if minimum_total >= content_width:
            scale = content_width / minimum_total
            widths_in = [width * scale for width in minimum]
        else:
            remaining = content_width - minimum_total
            needs = [max(desired[i] - minimum[i], 0.0) for i in range(ncols)]
            total_need = sum(needs)
            if total_need > 0:
                widths_in = [
                    minimum[i] + remaining * needs[i] / total_need
                    for i in range(ncols)
                ]
            else:
                widths_in = [width + remaining / ncols for width in minimum]
    widths = [Inches(width) for width in widths_in]
    aligns = block.get("aligns") or []
    size = style["sizes_pt"]["table"]
    for r_idx, row in enumerate(rows):
        for c_idx in range(ncols):
            cell = table.cell(r_idx, c_idx)
            cell.width = widths[c_idx]
            set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if c_idx < len(aligns):
                p.alignment = {
                    "left": WD_ALIGN_PARAGRAPH.LEFT,
                    "right": WD_ALIGN_PARAGRAPH.RIGHT,
                    "center": WD_ALIGN_PARAGRAPH.CENTER,
                }[aligns[c_idx]]
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            text = row[c_idx] if c_idx < len(row) else ""
            add_inline(
                p,
                text,
                style,
                size=size,
                bold=(r_idx == 0),
            )
            if r_idx == 0:
                set_cell_border(cell, top={"sz": 12}, bottom={"sz": 6})
            if r_idx == len(rows) - 1:
                set_cell_border(cell, bottom={"sz": 12})
    for r_idx in range(len(rows)):
        trPr = table.rows[r_idx]._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(OxmlElement("w:cantSplit"))
        if r_idx == 0 and trPr.find(qn("w:tblHeader")) is None:
            trPr.append(OxmlElement("w:tblHeader"))
    for c_idx, col in enumerate(table.columns):
        col.width = widths[c_idx]


def add_equation(doc, expr: str, number: int, style: dict) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.0
    usable = style["page"]["width_in"] - style["page"]["left_in"] - style["page"]["right_in"]
    col_width = (usable - style["columns"]["gap_in"]) / style["columns"]["count"]
    p.paragraph_format.tab_stops.add_tab_stop(
        Inches(col_width / 2), WD_TAB_ALIGNMENT.CENTER
    )
    p.paragraph_format.tab_stops.add_tab_stop(
        Inches(col_width), WD_TAB_ALIGNMENT.RIGHT
    )
    p.add_run("\t")
    add_math_runs(p, expr, style)
    run = p.add_run(f"\t({number})")
    set_run_font(run, style["fonts"]["math"])
    run.font.size = Pt(style["sizes_pt"]["body"])


def add_image(doc, block: dict, base_dir: Path, fig_number: int, style: dict) -> None:
    src = (base_dir / block["src"]).resolve()
    if not src.is_file():
        raise BuildError(f"image not found: {src}")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(src), width=Inches(3.2))
    caption = block.get("alt") or ""
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(2)
    cp.paragraph_format.space_after = Pt(6)
    cp.paragraph_format.line_spacing = 1.0
    if caption and not re.match(r"^(Fig\.|Figure)\s*\d+", caption):
        caption = f"Fig. {fig_number}. {caption}"
    add_inline(cp, caption, style, size=style["sizes_pt"]["caption"])


def build_document(meta: dict, blocks: list[dict], style: dict, base_dir: Path):
    title_block = extract_title_block(meta, blocks)
    normalize_headings(blocks)

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = style["fonts"]["body"]
    normal.font.size = Pt(style["sizes_pt"]["body"])
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), style["fonts"]["body"])
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = 1.0

    core = doc.core_properties
    if title_block["title"]:
        core.title = title_block["title"]
    if title_block["authors"]:
        core.author = title_block["authors"]

    configure_section(doc.sections[0], style, 1)

    title = title_block["title"] or "Untitled manuscript"
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    run = p.add_run(title)
    set_run_font(run, style["fonts"]["body"])
    run.font.size = Pt(style["sizes_pt"]["title"])

    if title_block["authors"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        add_inline(
            p,
            title_block["authors"],
            style,
            size=style["sizes_pt"]["authors"],
        )
        if title_block["affiliation"]:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(10)
            add_inline(
                p,
                title_block["affiliation"],
                style,
                size=style["sizes_pt"]["affiliation"],
                italic=True,
            )
        else:
            p.paragraph_format.space_after = Pt(10)

    if title_block["abstract"]:
        p = doc.add_paragraph()
        p.alignment = body_alignment(style)
        p.paragraph_format.first_line_indent = Inches(
            style["paragraph"]["body_first_line_indent_in"]
        )
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run("Abstract. ")
        set_run_font(run, style["fonts"]["body"])
        run.font.size = Pt(style["sizes_pt"]["abstract"])
        run.bold = True
        add_inline(
            p,
            title_block["abstract"],
            style,
            size=style["sizes_pt"]["abstract"],
            bold=True,
        )

    if title_block["keywords"]:
        p = doc.add_paragraph()
        p.alignment = body_alignment(style)
        p.paragraph_format.space_after = Pt(8)
        run = p.add_run("Index Terms. ")
        set_run_font(run, style["fonts"]["body"])
        run.font.size = Pt(style["sizes_pt"]["abstract"])
        run.bold = True
        run.italic = True
        add_inline(
            p,
            title_block["keywords"],
            style,
            size=style["sizes_pt"]["abstract"],
            bold=True,
            italic=True,
        )

    body_section = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_section(body_section, style, style["columns"]["count"])

    in_references = False
    eq_number = 0
    fig_number = 0
    indent = Inches(style["paragraph"]["body_first_line_indent_in"])
    hanging = Inches(style["paragraph"]["reference_hanging_in"])

    for block in blocks:
        kind = block["type"]
        if kind == "heading":
            if block["level"] <= 2:
                text = block.get("display_text") or block["text"]
                p = doc.add_paragraph()
                add_heading(p, text, style, 0)
                in_references = bool(
                    block.get("canonical") == "F"
                    or canonical_letter(strip_heading_label(block["text"])[1]) == "F"
                )
            else:
                p = doc.add_paragraph()
                add_heading(p, block["text"], style, 1)
        elif kind == "equation":
            eq_number += 1
            add_equation(doc, block["text"], eq_number, style)
        elif kind == "table":
            add_table(doc, block, style)
        elif kind == "image":
            fig_number += 1
            add_image(doc, block, base_dir, fig_number, style)
        elif kind == "paragraph":
            p = doc.add_paragraph()
            p.alignment = body_alignment(style)
            p.paragraph_format.line_spacing = 1.0
            if in_references:
                p.paragraph_format.left_indent = hanging
                p.paragraph_format.first_line_indent = -hanging
                p.paragraph_format.space_after = Pt(2)
                add_inline(p, block["text"], style, size=style["sizes_pt"]["reference"])
            else:
                p.paragraph_format.first_line_indent = indent
                p.paragraph_format.space_after = Pt(2)
                add_inline(p, block["text"], style)
        elif kind in ("bullet", "numbered"):
            p = doc.add_paragraph()
            p.alignment = body_alignment(style)
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.first_line_indent = Inches(-0.15)
            p.paragraph_format.space_after = Pt(2)
            if in_references:
                add_inline(
                    p, block["text"], style, size=style["sizes_pt"]["reference"]
                )
            else:
                prefix = "• " if kind == "bullet" else "1. "
                add_inline(p, prefix + block["text"], style)
        else:
            continue

    final_section = doc.add_section(WD_SECTION.CONTINUOUS)
    configure_section(final_section, style, 1)
    return doc


def export_pdf(docx_path: Path, pdf_path: Path) -> int:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise BuildError(
            "LibreOffice (soffice) is not on PATH; install it or pass --no-pdf"
        )
    with tempfile.TemporaryDirectory(prefix="ieee-docx-pdf-") as tmp:
        tmp_path = Path(tmp)
        profile = tmp_path / "lo-profile"
        profile.mkdir()
        cmd = [
            soffice,
            "--headless",
            "--norestore",
            f"-env:UserInstallation={profile.as_uri()}",
            "--convert-to",
            "pdf",
            "--outdir",
            str(tmp_path),
            str(docx_path.resolve()),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        produced = tmp_path / (docx_path.stem + ".pdf")
        if result.returncode != 0 or not produced.is_file():
            raise BuildError(
                "LibreOffice PDF export failed: "
                f"exit {result.returncode}; stdout={result.stdout.strip()!r}; "
                f"stderr={result.stderr.strip()!r}"
            )
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(produced), str(pdf_path))
    from pypdf import PdfReader

    return len(PdfReader(str(pdf_path)).pages)


def main(argv: list[str] | None = None) -> int:
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Convert a markdown manuscript to a two-column IEEE-style DOCX and optional PDF."
    )
    parser.add_argument("input", type=Path, help="markdown manuscript")
    parser.add_argument(
        "-o",
        "--out",
        type=Path,
        default=None,
        help="output .docx path (default: input path with .docx suffix)",
    )
    parser.add_argument(
        "--pdf",
        type=Path,
        default=None,
        help="output .pdf path (default: output path with .pdf suffix)",
    )
    parser.add_argument(
        "--no-pdf",
        action="store_true",
        help="skip LibreOffice PDF export and page count",
    )
    parser.add_argument(
        "--style",
        type=Path,
        default=script_dir / "ieee-style.json",
        help="layout and style JSON (default: report/ieee-style.json)",
    )
    args = parser.parse_args(argv)
    if args.no_pdf and args.pdf:
        parser.error("--pdf and --no-pdf cannot be used together")
    source = args.input
    if not source.is_file():
        print(f"error: manuscript not found: {source}", file=sys.stderr)
        return 2
    out_docx = args.out or source.with_suffix(".docx")
    out_pdf = args.pdf or out_docx.with_suffix(".pdf")
    out_docx.parent.mkdir(parents=True, exist_ok=True)
    try:
        style = load_style(args.style)
        meta, blocks = parse_markdown(source.read_text(encoding="utf-8"))
        doc = build_document(meta, blocks, style, source.resolve().parent)
        doc.save(str(out_docx))
        print(f"Wrote DOCX: {out_docx}")
        if not args.no_pdf:
            pages = export_pdf(out_docx, out_pdf)
            print(f"Wrote PDF: {out_pdf}")
            print(f"Page count: {pages}")
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
