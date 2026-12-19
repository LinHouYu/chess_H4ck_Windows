"""A small, dependency-free Markdown renderer for the AI output pane.

It intentionally covers the constructs LLM answers use most: headings, bold,
italic, inline code, fenced code blocks, bullet/numbered lists, blockquotes,
horizontal rules, links and simple pipe tables.
"""
from __future__ import annotations

import re
import unicodedata
import webbrowser
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence


@dataclass(frozen=True)
class InlineSpan:
    text: str
    tags: frozenset[str] = frozenset()
    url: Optional[str] = None


_INLINE_RE = re.compile(
    r"(?P<code>`[^`\n]+`)"
    r"|(?P<bold>\*\*[^\n]+?\*\*)"
    r"|(?P<bold2>__[^\n]+?__)"
    r"|(?P<strike>~~[^\n]+?~~)"
    r"|(?P<link>\[[^\]\n]+\]\([^)\s]+\))"
    r"|(?P<italic>\*[^*\n]+?\*)"
    r"|(?P<italic2>_[^_\n]+?_)"
)

_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
_HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
_HR_RE = re.compile(r"^\s{0,3}([-*_])(?:\s*\1){2,}\s*$")
_QUOTE_RE = re.compile(r"^\s{0,3}>\s?(.*)$")
_LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
_TABLE_SEP_CELL_RE = re.compile(r"^:?-{3,}:?$")


def parse_inline(text: str, tags: frozenset[str] = frozenset(), url: Optional[str] = None) -> List[InlineSpan]:
    """Parse inline Markdown into styled text spans (recursive for nesting)."""
    spans: List[InlineSpan] = []
    pos = 0
    for match in _INLINE_RE.finditer(text):
        if match.start() > pos:
            spans.append(InlineSpan(text[pos:match.start()], tags, url))
        token = match.group(0)
        kind = match.lastgroup or ""
        if kind == "code":
            spans.append(InlineSpan(token[1:-1], tags | {"code"}, url))
        elif kind in ("bold", "bold2"):
            spans.extend(parse_inline(token[2:-2], tags | {"bold"}, url))
        elif kind == "strike":
            spans.extend(parse_inline(token[2:-2], tags | {"strike"}, url))
        elif kind == "link":
            inside = token[1:-1]
            if "](" in inside:
                label, link = inside.split("](", 1)
                spans.extend(parse_inline(label, tags | {"link"}, link))
            else:
                spans.append(InlineSpan(token, tags, url))
        else:  # italic / italic2
            spans.extend(parse_inline(token[1:-1], tags | {"italic"}, url))
        pos = match.end()
    if pos < len(text):
        spans.append(InlineSpan(text[pos:], tags, url))
    return spans


def _split_table_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def _is_table_separator(line: str) -> bool:
    if "|" not in line:
        return False
    cells = _split_table_row(line)
    return bool(cells) and all(_TABLE_SEP_CELL_RE.match(cell) for cell in cells)


def _is_block_start(lines: Sequence[str], index: int) -> bool:
    line = lines[index]
    if not line.strip():
        return True
    if _FENCE_RE.match(line):
        return True
    if _HEADING_RE.match(line) or _HR_RE.match(line) or _QUOTE_RE.match(line) or _LIST_RE.match(line):
        return True
    if "|" in line and index + 1 < len(lines) and _is_table_separator(lines[index + 1]):
        return True
    return False


def parse_markdown(text: str) -> List[Dict[str, Any]]:
    """Parse the block structure used by the output renderer."""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    blocks: List[Dict[str, Any]] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue

        fence = _FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)
            language = fence.group(2).strip()
            i += 1
            code_lines: List[str] = []
            closing = re.compile(r"^\s{0,3}" + re.escape(marker[0]) + r"{" + str(len(marker)) + r",}\s*$")
            while i < len(lines) and not closing.match(lines[i]):
                code_lines.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            blocks.append({"type": "code", "language": language, "text": "\n".join(code_lines)})
            continue

        heading = _HEADING_RE.match(line)
        if heading:
            blocks.append({"type": "heading", "level": len(heading.group(1)), "text": heading.group(2)})
            i += 1
            continue

        if _HR_RE.match(line):
            blocks.append({"type": "hr"})
            i += 1
            continue

        if "|" in line and i + 1 < len(lines) and _is_table_separator(lines[i + 1]):
            header = _split_table_row(line)
            i += 2
            rows: List[List[str]] = []
            while i < len(lines) and lines[i].strip() and "|" in lines[i]:
                rows.append(_split_table_row(lines[i]))
                i += 1
            blocks.append({"type": "table", "header": header, "rows": rows})
            continue

        quote = _QUOTE_RE.match(line)
        if quote:
            quote_lines: List[str] = [quote.group(1)]
            i += 1
            while i < len(lines):
                q = _QUOTE_RE.match(lines[i])
                if not q:
                    break
                quote_lines.append(q.group(1))
                i += 1
            blocks.append({"type": "quote", "text": "\n".join(quote_lines)})
            continue

        item = _LIST_RE.match(line)
        if item:
            indent = item.group(1).replace("\t", "    ")
            marker = item.group(2)
            content = item.group(3).strip()
            ordered = marker[0].isdigit()
            depth = min(4, len(indent) // 2)
            if ordered:
                marker = marker[:-1] + "." if marker.endswith(")") else marker
                prefix = marker + " "
            else:
                prefix = ""
                lower = content.lower()
                if lower.startswith("[ ] "):
                    prefix = "☐ "
                    content = content[4:]
                elif lower.startswith("[x] "):
                    prefix = "☑ "
                    content = content[4:]
                else:
                    prefix = "• "
            blocks.append(
                {
                    "type": "list_item",
                    "ordered": ordered,
                    "marker": prefix,
                    "depth": depth,
                    "text": content,
                }
            )
            i += 1
            continue

        # Paragraph: consume until a blank line or another block starts.
        para_lines = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not _is_block_start(lines, i):
            para_lines.append(lines[i])
            i += 1
        blocks.append({"type": "paragraph", "text": "\n".join(para_lines)})
    return blocks


# ---------------------------------------------------------------------------
# Tk rendering
# ---------------------------------------------------------------------------

def _display_width(text: str) -> int:
    width = 0
    for ch in text:
        width += 2 if unicodedata.east_asian_width(ch) in {"W", "F"} else 1
    return width


def _pad_cell(text: str, width: int) -> str:
    return text + " " * max(0, width - _display_width(text))


def configure_markdown_tags(
    widget,
    text_color: str,
    muted_color: str,
    accent_color: str,
) -> None:
    """Create all static text tags used by :func:`render_markdown`."""
    body = ("Microsoft YaHei UI", 9)
    bold = ("Microsoft YaHei UI", 9, "bold")
    italic = ("Microsoft YaHei UI", 9, "italic")
    bold_italic = ("Microsoft YaHei UI", 9, "bold", "italic")
    mono = ("Cascadia Mono", 8)
    widget.tag_configure("md_text", font=body, foreground=text_color)
    widget.tag_configure("md_bold", font=bold)
    widget.tag_configure("md_italic", font=italic)
    widget.tag_configure("md_bold_italic", font=bold_italic)
    widget.tag_configure("md_inline_code", font=mono, foreground="#a5f3fc", background="#1f2937")
    widget.tag_configure("md_code_block", font=mono, foreground="#a5f3fc", background="#0b1220")
    widget.tag_configure("md_h1", font=("Microsoft YaHei UI", 14, "bold"), foreground=accent_color, spacing1=4, spacing3=2)
    widget.tag_configure("md_h2", font=("Microsoft YaHei UI", 12, "bold"), foreground=text_color, spacing1=4, spacing3=2)
    widget.tag_configure("md_h3", font=("Microsoft YaHei UI", 10, "bold"), foreground=accent_color, spacing1=3, spacing3=1)
    widget.tag_configure("md_h4", font=("Microsoft YaHei UI", 9, "bold"), foreground=text_color, spacing1=2)
    widget.tag_configure("md_strike", overstrike=True)
    widget.tag_configure("md_link", foreground=accent_color, underline=True)
    widget.tag_configure("md_quote", foreground=muted_color, lmargin1=14, lmargin2=14)
    widget.tag_configure("md_hr", foreground="#3f3f46")
    widget.tag_configure("md_table", font=mono, foreground=text_color)
    widget.tag_configure("md_table_header", font=("Cascadia Mono", 8, "bold"), foreground=accent_color)
    for depth in range(5):
        widget.tag_configure(
            f"md_list_{depth}",
            lmargin1=8 + depth * 16,
            lmargin2=24 + depth * 16,
        )


def _insert_spans(
    widget,
    spans: Sequence[InlineSpan],
    base_tags: Sequence[str] = ("md_text",),
    link_state: Optional[List[int]] = None,
) -> None:
    if link_state is None:
        link_state = [0]
    for span in spans:
        tags: List[str] = []
        if "code" in span.tags:
            tags.append("md_inline_code")
        elif "bold" in span.tags and "italic" in span.tags:
            tags.append("md_bold_italic")
        elif "bold" in span.tags:
            tags.append("md_bold")
        elif "italic" in span.tags:
            tags.append("md_italic")
        else:
            tags.extend(base_tags)
        if "strike" in span.tags:
            tags.append("md_strike")
        if "link" in span.tags:
            tags.append("md_link")
        link_tag: Optional[str] = None
        if span.url:
            link_tag = f"md_href_{link_state[0]}"
            link_state[0] += 1
            tags.append(link_tag)
        start = widget.index("end-1c")
        widget.insert("end", span.text, tuple(tags))
        end = widget.index("end-1c")
        if link_tag:
            widget.tag_configure(link_tag, foreground="#38bdf8", underline=True)
            widget.tag_bind(
                link_tag,
                "<Button-1>",
                lambda _event, target=span.url: _open_link(target),
            )
        # Keep lmargin tags on wrapped lines too.
        if base_tags and base_tags[0].startswith("md_list_"):
            widget.tag_add(base_tags[0], start, end)


def _open_link(target: Optional[str]) -> None:
    if target:
        try:
            webbrowser.open(target)
        except Exception:
            pass


def _render_table(widget, block: Dict[str, Any]) -> None:
    header: List[str] = block.get("header") or []
    rows: List[List[str]] = block.get("rows") or []
    if not header:
        return
    col_count = max([len(header)] + [len(row) for row in rows])
    all_rows = [header] + rows
    widths = [0] * col_count
    for row in all_rows:
        for idx in range(col_count):
            cell = row[idx] if idx < len(row) else ""
            widths[idx] = max(widths[idx], _display_width(cell))

    def format_row(row: List[str]) -> str:
        return " │ ".join(
            _pad_cell(row[idx] if idx < len(row) else "", widths[idx])
            for idx in range(col_count)
        ).rstrip()

    widget.insert("end", format_row(header) + "\n", ("md_table_header",))
    widget.insert(
        "end",
        "─┼─".join("─" * widths[idx] for idx in range(col_count)) + "\n",
        ("md_table",),
    )
    for row in rows:
        widget.insert("end", format_row(row) + "\n", ("md_table",))


def render_markdown(widget, markdown_text: str) -> None:
    """Insert rendered Markdown at the end of a Tk Text widget.

    The caller should put the widget in ``normal`` state before calling and
    restore ``disabled`` afterwards.
    """
    blocks = parse_markdown(markdown_text or "")
    link_state = [0]
    for index, block in enumerate(blocks):
        kind = block["type"]
        if kind == "heading":
            level = max(1, min(4, int(block.get("level", 1))))
            plain = "".join(span.text for span in parse_inline(block.get("text", "")))
            widget.insert("end", plain + "\n", (f"md_h{level}",))
        elif kind == "paragraph":
            _insert_spans(widget, parse_inline(block["text"]), ("md_text",), link_state)
            widget.insert("end", "\n", ("md_text",))
        elif kind == "list_item":
            depth = int(block.get("depth", 0))
            list_tag = f"md_list_{min(4, max(0, depth))}"
            widget.insert("end", str(block.get("marker", "• ")), (list_tag, "md_text"))
            _insert_spans(widget, parse_inline(block.get("text", "")), (list_tag,), link_state)
            widget.insert("end", "\n", (list_tag, "md_text"))
        elif kind == "quote":
            for line in (block.get("text") or "").split("\n"):
                widget.insert("end", "▎ ", ("md_quote",))
                _insert_spans(widget, parse_inline(line), ("md_quote",), link_state)
                widget.insert("end", "\n", ("md_quote",))
        elif kind == "code":
            code_text = (block.get("text") or "").rstrip("\n")
            for code_line in code_text.split("\n"):
                widget.insert("end", code_line + "\n", ("md_code_block",))
        elif kind == "table":
            _render_table(widget, block)
        elif kind == "hr":
            widget.insert("end", "─" * 42 + "\n", ("md_hr",))

        # Blank line between non-list blocks (or after the last list item).
        if kind != "list_item" or index == len(blocks) - 1 or blocks[index + 1]["type"] != "list_item":
            widget.insert("end", "\n", ("md_text",))
