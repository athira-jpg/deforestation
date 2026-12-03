#!/usr/bin/env python3
"""Render final_report.md to a dependency-free DOCX and print-friendly HTML."""

from html import escape
from pathlib import Path
import re
import textwrap
import zipfile
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "final_report.md"
DOCX = ROOT / "final_report.docx"
HTML = ROOT / "final_report.html"
PDF = ROOT / "final_report.pdf"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
ET.register_namespace("w", W)
ET.register_namespace("r", R)

INLINE_RE = re.compile(r"(\*\*.*?\*\*|`.*?`|\[.*?\]\(.*?\))")


def inline_parts(text):
    parts = []
    for token in INLINE_RE.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**"):
            parts.append((token[2:-2], "bold", None))
        elif token.startswith("`") and token.endswith("`"):
            parts.append((token[1:-1], "code", None))
        elif token.startswith("["):
            match = re.match(r"\[(.*?)\]\((.*?)\)", token)
            if match:
                parts.append((match.group(1), "link", match.group(2)))
            else:
                parts.append((token, "normal", None))
        else:
            parts.append((token, "normal", None))
    return parts


def parse_markdown(text):
    lines = text.splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.strip() == "{{include:sql/forestquery.sql}}":
            sql = (ROOT / "sql" / "forestquery.sql").read_text(encoding="utf-8").rstrip()
            blocks.append(("heading", (3, "Complete PostgreSQL script")))
            blocks.append(("code", sql))
            i += 1
            continue
        if line.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            blocks.append(("code", "\n".join(code)))
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [cell.strip() for cell in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
                    rows.append(cells)
                i += 1
            if rows:
                blocks.append(("table", rows))
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            blocks.append(("heading", (len(heading.group(1)), heading.group(2))))
        else:
            blocks.append(("paragraph", line))
        i += 1
    return blocks


def html_inline(text):
    out = []
    for value, kind, href in inline_parts(text):
        safe = escape(value)
        if kind == "bold":
            out.append(f"<strong>{safe}</strong>")
        elif kind == "code":
            out.append(f"<code>{safe}</code>")
        elif kind == "link":
            out.append(f'<a href="{escape(href, quote=True)}">{safe}</a>')
        else:
            out.append(safe)
    return "".join(out)


def render_html(blocks):
    rendered = []
    for kind, value in blocks:
        if kind == "heading":
            level, text = value
            tag = "h1" if level == 1 else "h2" if level == 2 else "h3"
            rendered.append(f"<{tag}>{html_inline(text)}</{tag}>")
        elif kind == "paragraph":
            rendered.append(f"<p>{html_inline(value)}</p>")
        elif kind == "code":
            rendered.append(f"<pre><code>{escape(value)}</code></pre>")
        elif kind == "table":
            head = value[0]
            body = value[1:]
            rendered.append("<table><thead><tr>" + "".join(
                f"<th>{html_inline(cell)}</th>" for cell in head
            ) + "</tr></thead><tbody>")
            for row in body:
                rendered.append("<tr>" + "".join(
                    f"<td>{html_inline(cell)}</td>" for cell in row
                ) + "</tr>")
            rendered.append("</tbody></table>")
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>ForestQuery: Global Deforestation, 1990–2016</title>
<style>
@page { size: A4; margin: 18mm 17mm 18mm; }
* { box-sizing: border-box; }
body { font: 10pt/1.48 Arial, sans-serif; color: #23313f; max-width: 190mm; margin: 0 auto; }
h1 { color: #153b5b; font-size: 24pt; line-height: 1.15; margin: 0 0 8pt; }
h2 { color: #153b5b; font-size: 16pt; margin: 22pt 0 8pt; border-bottom: 1px solid #d5e0e8; padding-bottom: 4pt; }
h3 { color: #1d5b78; font-size: 12pt; margin: 15pt 0 6pt; }
p { margin: 0 0 9pt; }
table { width: 100%; border-collapse: collapse; margin: 8pt 0 12pt; font-size: 8.5pt; page-break-inside: avoid; }
th { background: #153b5b; color: #fff; text-align: left; }
th, td { padding: 5pt 6pt; border: 1px solid #ccd7df; vertical-align: top; }
tbody tr:nth-child(even) { background: #f2f6f8; }
pre { white-space: pre-wrap; overflow-wrap: anywhere; background: #f2f5f7; border-left: 3px solid #4d8199; padding: 8pt; font: 7.5pt/1.35 Consolas, monospace; page-break-inside: avoid; }
code { font: 0.92em Consolas, monospace; }
a { color: #1d5b78; text-decoration: none; }
@media print { h2, h3 { page-break-after: avoid; } p { orphans: 3; widows: 3; } }
</style></head><body>
""" + "\n".join(rendered) + "</body></html>"


def qname(local):
    return f"{{{W}}}{local}"


def add_run(parent, text, kind="normal"):
    run = ET.SubElement(parent, qname("r"))
    props = ET.SubElement(run, qname("rPr"))
    font = ET.SubElement(props, qname("rFonts"))
    font.set(qname("ascii"), "Consolas" if kind == "code" else "Arial")
    font.set(qname("hAnsi"), "Consolas" if kind == "code" else "Arial")
    size = ET.SubElement(props, qname("sz"))
    size.set(qname("val"), "18" if kind == "code" else "21")
    if kind == "bold":
        ET.SubElement(props, qname("b"))
    elif kind == "code":
        color = ET.SubElement(props, qname("color"))
        color.set(qname("val"), "33485A")
    node = ET.SubElement(run, qname("t"))
    if text.startswith(" ") or text.endswith(" ") or "\n" in text:
        node.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    node.text = text
    return run


def add_paragraph(parent, text="", style="normal"):
    para = ET.SubElement(parent, qname("p"))
    ppr = ET.SubElement(para, qname("pPr"))
    spacing = ET.SubElement(ppr, qname("spacing"))
    spacing.set(qname("after"), "140" if style == "normal" else "100")
    spacing.set(qname("line"), "280")
    if style in ("title", "heading1", "heading2"):
        borders = None
        if style != "title":
            borders = ET.SubElement(ppr, qname("keepNext"))
        if style == "title":
            spacing.set(qname("after"), "220")
        align = ET.SubElement(ppr, qname("jc"))
        align.set(qname("val"), "left")
    if style == "code":
        shd = ET.SubElement(ppr, qname("shd"))
        shd.set(qname("fill"), "F2F5F7")
        ind = ET.SubElement(ppr, qname("ind"))
        ind.set(qname("left"), "120")
    if style == "title":
        add_run(para, text, "bold")
        for r in para.findall(qname("r")):
            size = r.find(f"{qname('rPr')}/{qname('sz')}")
            size.set(qname("val"), "38")
            col = ET.SubElement(r.find(qname("rPr")), qname("color"))
            col.set(qname("val"), "153B5B")
    elif style in ("heading1", "heading2"):
        add_run(para, text, "bold")
        for r in para.findall(qname("r")):
            props = r.find(qname("rPr"))
            size = props.find(qname("sz"))
            size.set(qname("val"), "30" if style == "heading1" else "24")
            color = ET.SubElement(props, qname("color"))
            color.set(qname("val"), "153B5B" if style == "heading1" else "1D5B78")
    elif style == "code":
        for idx, part in enumerate(text.split("\n")):
            if idx:
                run = ET.SubElement(para, qname("r"))
                ET.SubElement(run, qname("br"))
            add_run(para, part, "code")
    else:
        for value, kind, _href in inline_parts(text):
            add_run(para, value, "bold" if kind == "bold" else "code" if kind == "code" else "normal")
    return para


def add_table(parent, rows):
    table = ET.SubElement(parent, qname("tbl"))
    tblpr = ET.SubElement(table, qname("tblPr"))
    borders = ET.SubElement(tblpr, qname("tblBorders"))
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = ET.SubElement(borders, qname(edge))
        border.set(qname("val"), "single")
        border.set(qname("sz"), "4")
        border.set(qname("color"), "CCD7DF")
    widths = max(len(row) for row in rows)
    for row_index, row in enumerate(rows):
        tr = ET.SubElement(table, qname("tr"))
        for value in row:
            cell = ET.SubElement(tr, qname("tc"))
            tcpr = ET.SubElement(cell, qname("tcPr"))
            if row_index == 0:
                shading = ET.SubElement(tcpr, qname("shd"))
                shading.set(qname("fill"), "153B5B")
            margins = ET.SubElement(tcpr, qname("tcMar"))
            for edge in ("top", "start", "bottom", "end"):
                margin = ET.SubElement(margins, qname(edge))
                margin.set(qname("w"), "75")
                margin.set(qname("type"), "dxa")
            p = ET.SubElement(cell, qname("p"))
            pp = ET.SubElement(p, qname("pPr"))
            sp = ET.SubElement(pp, qname("spacing"))
            sp.set(qname("after"), "0")
            for text, kind, _href in inline_parts(value):
                run = add_run(p, text, "bold" if row_index == 0 or kind == "bold" else "normal")
                if row_index == 0:
                    c = ET.SubElement(run.find(qname("rPr")), qname("color"))
                    c.set(qname("val"), "FFFFFF")
                    sz = run.find(f"{qname('rPr')}/{qname('sz')}")
                    sz.set(qname("val"), "18")
                elif widths >= 4:
                    sz = run.find(f"{qname('rPr')}/{qname('sz')}")
                    sz.set(qname("val"), "17")


def render_docx(blocks):
    document = ET.Element(qname("document"))
    body = ET.SubElement(document, qname("body"))
    for kind, value in blocks:
        if kind == "heading":
            level, text = value
            add_paragraph(body, text, "title" if level == 1 else "heading1" if level == 2 else "heading2")
        elif kind == "paragraph":
            add_paragraph(body, value)
        elif kind == "code":
            add_paragraph(body, value, "code")
        elif kind == "table":
            add_table(body, value)
    section = ET.SubElement(body, qname("sectPr"))
    page_size = ET.SubElement(section, qname("pgSz"))
    page_size.set(qname("w"), "11906")
    page_size.set(qname("h"), "16838")
    margins = ET.SubElement(section, qname("pgMar"))
    for attr, value in (("top", "1020"), ("right", "1020"), ("bottom", "1020"), ("left", "1020"), ("header", "500"), ("footer", "500"), ("gutter", "0")):
        margins.set(qname(attr), value)
    content_types = ET.Element(f"{{{CT}}}Types")
    for ext, mime in (("rels", "application/vnd.openxmlformats-package.relationships+xml"), ("xml", "application/xml")):
        node = ET.SubElement(content_types, f"{{{CT}}}Default")
        node.set("Extension", ext)
        node.set("ContentType", mime)
    override = ET.SubElement(content_types, f"{{{CT}}}Override")
    override.set("PartName", "/word/document.xml")
    override.set("ContentType", "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml")
    relationships = ET.Element(f"{{{PKG_REL}}}Relationships")
    rel = ET.SubElement(relationships, f"{{{PKG_REL}}}Relationship")
    rel.set("Id", "rId1")
    rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument")
    rel.set("Target", "word/document.xml")
    with zipfile.ZipFile(DOCX, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", ET.tostring(content_types, encoding="utf-8", xml_declaration=True))
        archive.writestr("_rels/.rels", ET.tostring(relationships, encoding="utf-8", xml_declaration=True))
        archive.writestr("word/document.xml", ET.tostring(document, encoding="utf-8", xml_declaration=True))


def pdf_literal(text):
    text = text.translate({
        ord("–"): ord("-"),
        ord("—"): ord("-"),
        ord("−"): ord("-"),
        ord("²"): ord("2"),
        ord("’"): ord("'"),
    })
    return b"<" + text.encode("cp1252", errors="replace").hex().upper().encode("ascii") + b">"


def render_pdf(blocks):
    page_width, page_height = 595, 842
    left, right = 48, 48
    pages = []
    commands = []
    y = 68

    def new_page():
        nonlocal commands, y
        if commands:
            pages.append(commands)
        commands = []
        y = 68

    def ensure(height):
        if y + height > page_height - 58:
            new_page()

    def wrapped_table_rows(rows):
        rendered = []
        total_height = 8
        for row_index, row in enumerate(rows):
            max_width = 100 if len(row) >= 4 else 104
            wrapped = textwrap.wrap("  |  ".join(row), width=max_width,
                                    break_long_words=True, break_on_hyphens=False) or [""]
            size = 8.3 if len(row) >= 4 else 9.0
            rendered.append((wrapped, size))
            total_height += len(wrapped) * size * 1.45 + (5 if row_index == 0 else 2)
        return rendered, total_height

    def wrapped_code_line(line):
        indent = len(line) - len(line.lstrip(" "))
        contents = textwrap.wrap(
            line[indent:],
            width=max(1, 108 - indent),
            break_long_words=True,
            break_on_hyphens=False,
            replace_whitespace=False,
            drop_whitespace=False,
        ) or [""]
        return [(" " * indent) + part for part in contents]

    def text_line(text, font="F1", size=9.5, color=(0.16, 0.22, 0.28), indent=0):
        nonlocal y
        ensure(size * 1.5)
        r, g, b = color
        commands.append(
            f"{r:.3f} {g:.3f} {b:.3f} rg BT /{font} {size:.1f} Tf "
            f"{left + indent} {page_height - y:.1f} Td ".encode("ascii")
            + pdf_literal(text)
            + b" Tj ET"
        )
        y += size * 1.45

    for block_index, (kind, value) in enumerate(blocks):
        if kind == "heading":
            level, title = value
            if level == 1:
                ensure(46)
                y += 6
                text_line(title, "F2", 21, (0.08, 0.23, 0.36))
                y += 3
            elif level == 2:
                ensure(38)
                y += 8
                text_line(title, "F2", 15, (0.08, 0.23, 0.36))
                y += 2
            else:
                required = 30
                if block_index + 1 < len(blocks):
                    next_kind, next_value = blocks[block_index + 1]
                    if next_kind == "table":
                        _, next_height = wrapped_table_rows(next_value)
                        required += next_height
                    elif next_kind == "code":
                        code_lines = sum(
                            len(wrapped_code_line(line))
                            for line in next_value.splitlines()
                        )
                        code_height = code_lines * 7.3 * 1.45 + 9
                        if code_height > page_height - 190:
                            if y > 68:
                                new_page()
                        else:
                            required += code_height
                ensure(required)
                y += 5
                text_line(title, "F2", 11.5, (0.11, 0.36, 0.47))
                y += 1
        elif kind == "paragraph":
            plain = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", value)
            plain = plain.replace("**", "").replace("`", "")
            wrapped = textwrap.wrap(plain, width=99, break_long_words=True, break_on_hyphens=False) or [""]
            ensure(len(wrapped) * 15 + 10)
            for line in wrapped:
                text_line(line)
            y += 4
        elif kind == "code":
            wrapped_code = []
            for source_line in value.splitlines():
                for line in wrapped_code_line(source_line):
                    wrapped_code.append(line)
            code_height = len(wrapped_code) * 7.3 * 1.45 + 9
            if code_height <= page_height - 190:
                ensure(code_height)
            elif y > 130:
                new_page()
            y += 2
            for line in wrapped_code:
                text_line(line, "F3", 7.3, (0.20, 0.29, 0.36), 7)
            y += 5
        elif kind == "table":
            rendered_rows, estimated_height = wrapped_table_rows(value)
            ensure(estimated_height)
            for row_index, (wrapped, font_size) in enumerate(rendered_rows):
                ensure(len(wrapped) * font_size * 1.45 + 4)
                for wrapped_line in wrapped:
                    text_line(wrapped_line, "F2" if row_index == 0 else "F1",
                              font_size,
                              (0.08, 0.23, 0.36) if row_index == 0 else (0.16, 0.22, 0.28))
                if row_index == 0:
                    y += 1
                    commands.append(
                        f"0.72 0.79 0.84 RG 0.5 w {left} {page_height-y:.1f} m "
                        f"{page_width-right} {page_height-y:.1f} l S".encode("ascii")
                    )
                    y += 4
                else:
                    y += 2
            y += 3

    if commands:
        pages.append(commands)
    if not pages:
        pages.append([])

    page_refs = [f"{6 + 2 * index} 0 R" for index in range(len(pages))]
    objects = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: f"<< /Type /Pages /Kids [{' '.join(page_refs)}] /Count {len(pages)} >>".encode("ascii"),
        3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        4: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        5: b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>",
    }
    for index, page_commands in enumerate(pages):
        page_id = 6 + 2 * index
        content_id = page_id + 1
        footer = (
            f"0.75 0.81 0.85 RG 0.5 w {left} 42 m {page_width-right} 42 l S\n"
            f"0.31 0.39 0.45 rg BT /F1 8 Tf {left} 27 Td "
        ).encode("ascii") + pdf_literal("ForestQuery | 1990–2016") + b" Tj ET\n"
        footer += (
            f"0.31 0.39 0.45 rg BT /F1 8 Tf {page_width-right-55} 27 Td "
        ).encode("ascii") + pdf_literal(f"Page {index + 1} of {len(pages)}") + b" Tj ET\n"
        stream = b"\n".join(page_commands) + b"\n" + footer
        objects[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_width} {page_height}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode("ascii")
        objects[content_id] = (
            f"<< /Length {len(stream)} >>\nstream\n".encode("ascii")
            + stream
            + b"endstream"
        )
    max_id = max(objects)
    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0] * (max_id + 1)
    for object_id in range(1, max_id + 1):
        offsets[object_id] = len(output)
        output.extend(f"{object_id} 0 obj\n".encode("ascii"))
        output.extend(objects[object_id])
        output.extend(b"\nendobj\n")
    xref_offset = len(output)
    output.extend(f"xref\n0 {max_id + 1}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        f"trailer\n<< /Size {max_id + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    PDF.write_bytes(output)


def main():
    blocks = parse_markdown(SOURCE.read_text(encoding="utf-8"))
    HTML.write_text(render_html(blocks), encoding="utf-8")
    render_docx(blocks)
    render_pdf(blocks)
    print(f"Created {DOCX.name}, {HTML.name}, and {PDF.name} from {SOURCE.name}")


if __name__ == "__main__":
    main()
