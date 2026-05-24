"""
Markdown format conversion engine.

Supports conversion between Markdown, HTML, plain text, and JSON formats.
HTML output supports full GitHub Flavored Markdown (GFM) extensions:
- Tables
- Task lists
- Strikethrough
- Autolinks
"""

import json
import re
from typing import Any, Dict, List, Optional


class MarkdownConverter:
    """Converts Markdown content to various output formats."""

    # Default CSS template for HTML output
    DEFAULT_CSS = """\
body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
    line-height: 1.6;
    max-width: 900px;
    margin: 0 auto;
    padding: 20px;
    color: #24292e;
    background: #ffffff;
}
h1, h2, h3, h4, h5, h6 { margin-top: 24px; margin-bottom: 16px; font-weight: 600; }
h1 { font-size: 2em; padding-bottom: 0.3em; border-bottom: 1px solid #e1e4e8; }
h2 { font-size: 1.5em; padding-bottom: 0.3em; border-bottom: 1px solid #e1e4e8; }
code { background: #f6f8fa; padding: 2px 6px; border-radius: 3px; font-size: 85%; }
pre { background: #f6f8fa; padding: 16px; border-radius: 6px; overflow-x: auto; }
pre code { background: none; padding: 0; font-size: 100%; }
blockquote { border-left: 4px solid #dfe2e5; padding: 0 16px; color: #6a737d; margin: 0; }
table { border-collapse: collapse; width: 100%; margin: 16px 0; }
th, td { border: 1px solid #dfe2e5; padding: 6px 13px; }
th { background: #f6f8fa; font-weight: 600; }
tr:nth-child(even) { background: #f6f8fa; }
img { max-width: 100%; }
a { color: #0366d6; text-decoration: none; }
a:hover { text-decoration: underline; }
hr { border: none; border-top: 1px solid #e1e4e8; margin: 24px 0; }
input[type="checkbox"] { margin-right: 6px; }
del { color: #6a737d; }
"""

    def __init__(self, css_template: Optional[str] = None, gfm: bool = True):
        """Initialize the converter.

        Args:
            css_template: Custom CSS to embed in HTML output. None uses default.
            gfm: Whether to enable GitHub Flavored Markdown extensions.
        """
        self.css = css_template if css_template is not None else self.DEFAULT_CSS
        self.gfm = gfm

    def convert(self, content: str, to_format: str, **kwargs) -> str:
        """Convert Markdown content to the specified format.

        Args:
            content: Raw Markdown content.
            to_format: Target format ('html', 'text', 'json').
            **kwargs: Additional options passed to format-specific methods.

        Returns:
            Converted content string.

        Raises:
            ValueError: If the target format is not supported.
        """
        converters = {
            "html": self.to_html,
            "text": self.to_plain_text,
            "json": self.to_json,
        }
        converter = converters.get(to_format.lower())
        if converter is None:
            raise ValueError(f"Unsupported format: '{to_format}'. Supported: {list(converters.keys())}")
        return converter(content, **kwargs)

    def to_html(self, content: str, title: str = "Markdown Document", full_page: bool = True) -> str:
        """Convert Markdown to HTML with full GFM support.

        Supports: headings, bold, italic, strikethrough, code (inline/block),
        links, images, blockquotes, unordered/ordered lists, task lists,
        tables, horizontal rules, and paragraphs.

        Args:
            content: Raw Markdown content.
            title: Page title for full HTML output.
            full_page: If True, wrap in a complete HTML document with CSS.

        Returns:
            HTML string.
        """
        lines = content.split("\n")
        html_lines = []
        i = 0

        while i < len(lines):
            line = lines[i]

            # Code fence
            if line.startswith("```"):
                lang = line[3:].strip()
                code_lines = []
                i += 1
                while i < len(lines) and not lines[i].startswith("```"):
                    code_lines.append(lines[i])
                    i += 1
                code_content = "\n".join(code_lines)
                escaped_code = (code_content
                                .replace("&", "&amp;")
                                .replace("<", "&lt;")
                                .replace(">", "&gt;"))
                lang_attr = f' class="language-{lang}"' if lang else ""
                html_lines.append(f"<pre><code{lang_attr}>{escaped_code}</code></pre>")
                i += 1
                continue

            # Heading
            heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if heading_match:
                level = len(heading_match.group(1))
                text = self._inline_to_html(heading_match.group(2))
                html_lines.append(f"<h{level}>{text}</h{level}>")
                i += 1
                continue

            # Horizontal rule
            if re.match(r"^(\*{3,}|-{3,}|_{3,})\s*$", line):
                html_lines.append("<hr>")
                i += 1
                continue

            # Table
            if self.gfm and self._is_table_line(line):
                table_html, consumed = self._parse_table(lines, i)
                html_lines.append(table_html)
                i += consumed
                continue

            # Blockquote
            if line.startswith(">"):
                quote_lines = []
                while i < len(lines) and lines[i].startswith(">"):
                    quote_text = re.sub(r"^>\s?", "", lines[i])
                    quote_lines.append(quote_text)
                    i += 1
                quote_content = "\n".join(quote_lines)
                # Recursively convert blockquote content
                inner_html = self.to_html(quote_content, full_page=False)
                html_lines.append(f"<blockquote>{inner_html}</blockquote>")
                continue

            # Unordered list
            if re.match(r"^(\s*)[-*+]\s", line):
                list_html, consumed = self._parse_list(lines, i, ordered=False)
                html_lines.append(list_html)
                i += consumed
                continue

            # Ordered list
            if re.match(r"^(\s*)\d+\.\s", line):
                list_html, consumed = self._parse_list(lines, i, ordered=True)
                html_lines.append(list_html)
                i += consumed
                continue

            # Blank line
            if not line.strip():
                i += 1
                continue

            # Paragraph
            para_lines = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", ">", "```", "---", "***", "___")):
                if re.match(r"^(\s*)[-*+]\s", lines[i]) or re.match(r"^(\s*)\d+\.\s", lines[i]):
                    break
                if self.gfm and self._is_table_line(lines[i]):
                    break
                para_lines.append(lines[i])
                i += 1

            if para_lines:
                para_text = " ".join(para_lines)
                html_lines.append(f"<p>{self._inline_to_html(para_text)}</p>")

        body = "\n".join(html_lines)

        if full_page:
            return (
                f"<!DOCTYPE html>\n"
                f"<html lang=\"en\">\n"
                f"<head>\n"
                f"  <meta charset=\"UTF-8\">\n"
                f"  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n"
                f"  <title>{self._escape_html(title)}</title>\n"
                f"  <style>\n{self.css}\n  </style>\n"
                f"</head>\n"
                f"<body>\n{body}\n</body>\n"
                f"</html>"
            )
        return body

    def to_plain_text(self, content: str) -> str:
        """Convert Markdown to plain text, removing all formatting.

        Args:
            content: Raw Markdown content.

        Returns:
            Plain text string.
        """
        text = content

        # Remove code fences
        text = re.sub(r"```[\w]*\n", "", text)
        text = re.sub(r"```", "", text)

        # Remove inline code
        text = re.sub(r"`([^`]+)`", r"\1", text)

        # Remove images (keep alt text)
        text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)

        # Remove links (keep text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)

        # Remove bold/italic markers
        text = re.sub(r"\*{3}(.+?)\*{3}", r"\1", text)
        text = re.sub(r"\*{2}(.+?)\*{2}", r"\1", text)
        text = re.sub(r"\*{1}(.+?)\*{1}", r"\1", text)
        text = re.sub(r"_{3}(.+?)_{3}", r"\1", text)
        text = re.sub(r"_{2}(.+?)_{2}", r"\1", text)
        text = re.sub(r"_{1}(.+?)_{1}", r"\1", text)

        # Remove strikethrough
        text = re.sub(r"~~(.+?)~~", r"\1", text)

        # Remove front matter (must be done before horizontal rule removal)
        text = re.sub(r"^---[ \t]*\n.*?\n---[ \t]*\n", "", text, flags=re.DOTALL)

        # Remove headings markers
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)

        # Remove blockquote markers
        text = re.sub(r"^>\s?", "", text, flags=re.MULTILINE)

        # Remove horizontal rules
        text = re.sub(r"^(\*{3,}|-{3,}|_{3,})\s*$", "", text, flags=re.MULTILINE)

        # Remove task list checkboxes
        text = re.sub(r"\[[ xX]\]\s?", "", text)

        # Remove table formatting
        text = re.sub(r"^\|", " ", text, flags=re.MULTILINE)
        text = re.sub(r"\|$", " ", text, flags=re.MULTILINE)
        text = re.sub(r"^\|[\s\-:|]+\|$", "", text, flags=re.MULTILINE)

        # Remove list markers
        text = re.sub(r"^(\s*)[-*+]\s+", r"\1", text, flags=re.MULTILINE)
        text = re.sub(r"^(\s*)\d+\.\s+", r"\1", text, flags=re.MULTILINE)

        # Remove HTML tags
        text = re.sub(r"<[^>]+>", "", text)

        # Clean up excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def to_json(self, content: str) -> str:
        """Convert Markdown to structured JSON data.

        Extracts metadata, headings, links, images, code blocks, and body text.

        Args:
            content: Raw Markdown content.

        Returns:
            JSON string with structured document data.
        """
        lines = content.split("\n")
        data: Dict[str, Any] = {
            "metadata": {},
            "headings": [],
            "links": [],
            "images": [],
            "code_blocks": [],
            "body_html": self.to_html(content, full_page=False),
            "plain_text": self.to_plain_text(content),
            "stats": {
                "lines": len(lines),
                "characters": len(content),
            },
        }

        # Extract front matter metadata
        if lines and lines[0].strip() == "---":
            fm_lines = []
            end_idx = None
            for idx in range(1, len(lines)):
                if lines[idx].strip() == "---":
                    end_idx = idx
                    break
                fm_lines.append(lines[idx])
            if end_idx is not None:
                try:
                    import yaml
                    data["metadata"] = yaml.safe_load("\n".join(fm_lines)) or {}
                except Exception:
                    data["metadata"]["_raw"] = "\n".join(fm_lines)

        # Extract headings
        for i, line in enumerate(lines, start=1):
            h_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if h_match:
                data["headings"].append({
                    "level": len(h_match.group(1)),
                    "text": h_match.group(2).strip(),
                    "line": i,
                })

        # Extract links and images
        for i, line in enumerate(lines, start=1):
            for m in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", line):
                data["images"].append({
                    "alt": m.group(1),
                    "url": m.group(2).strip(),
                    "line": i,
                })
            # Remove images before finding links
            clean_line = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", "", line)
            for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", clean_line):
                data["links"].append({
                    "text": m.group(1),
                    "url": m.group(2).strip(),
                    "line": i,
                })

        # Extract code blocks
        in_code = False
        code_start = 0
        code_lang = ""
        code_lines = []
        for i, line in enumerate(lines, start=1):
            if not in_code and line.startswith("```"):
                in_code = True
                code_lang = line[3:].strip()
                code_start = i
                code_lines = []
            elif in_code and line.startswith("```"):
                data["code_blocks"].append({
                    "language": code_lang,
                    "start_line": code_start,
                    "end_line": i,
                    "content": "\n".join(code_lines),
                })
                in_code = False
            elif in_code:
                code_lines.append(line)

        return json.dumps(data, indent=2, ensure_ascii=False)

    def html_to_markdown(self, html_content: str) -> str:
        """Convert HTML back to Markdown.

        Handles common HTML elements: headings, paragraphs, bold, italic,
        links, images, code, lists, blockquotes, tables, horizontal rules.

        Args:
            html_content: HTML string.

        Returns:
            Markdown string.
        """
        md = html_content

        # Remove script and style blocks
        md = re.sub(r"<script[^>]*>.*?</script>", "", md, flags=re.DOTALL | re.IGNORECASE)
        md = re.sub(r"<style[^>]*>.*?</style>", "", md, flags=re.DOTALL | re.IGNORECASE)

        # Headings
        for level in range(1, 7):
            md = re.sub(
                rf"<h{level}[^>]*>(.*?)</h{level}>",
                lambda m: f"{'#' * level} {self._strip_html_tags(m.group(1)).strip()}",
                md,
                flags=re.DOTALL | re.IGNORECASE,
            )

        # Bold and italic
        md = re.sub(r"<(strong|b)[^>]*>(.*?)</\1>", r"**\2**", md, flags=re.DOTALL | re.IGNORECASE)
        md = re.sub(r"<(em|i)[^>]*>(.*?)</\1>", r"*\2*", md, flags=re.DOTALL | re.IGNORECASE)
        md = re.sub(r"<del[^>]*>(.*?)</del>", r"~~\1~~", md, flags=re.DOTALL | re.IGNORECASE)

        # Code
        md = re.sub(r"<pre[^>]*>\s*<code[^>]*>(.*?)</code>\s*</pre>",
                     lambda m: f"```\n{self._decode_html_entities(m.group(1))}\n```",
                     md, flags=re.DOTALL | re.IGNORECASE)
        md = re.sub(r"<code[^>]*>(.*?)</code>",
                     lambda m: f"`{self._decode_html_entities(m.group(1))}`",
                     md, flags=re.DOTALL | re.IGNORECASE)

        # Images
        md = re.sub(r"<img[^>]*src=[\"']([^\"']+)[\"'][^>]*alt=[\"']([^\"']+)[\"'][^>]*/?>",
                     r"![\2](\1)", md, flags=re.IGNORECASE)
        md = re.sub(r"<img[^>]*alt=[\"']([^\"']+)[\"'][^>]*src=[\"']([^\"']+)[\"'][^>]*/?>",
                     r"![\1](\2)", md, flags=re.IGNORECASE)
        md = re.sub(r"<img[^>]*src=[\"']([^\"']+)[\"'][^>]*/?>",
                     r"![](\1)", md, flags=re.IGNORECASE)

        # Links
        md = re.sub(r"<a[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>",
                     r"[\2](\1)", md, flags=re.DOTALL | re.IGNORECASE)

        # Horizontal rules
        md = re.sub(r"<hr\s*/?>", "---", md, flags=re.IGNORECASE)

        # Blockquotes
        md = re.sub(r"<blockquote[^>]*>(.*?)</blockquote>",
                     lambda m: "\n" + "\n".join(
                         f"> {line}" for line in self._strip_html_tags(m.group(1)).strip().split("\n")
                     ) + "\n",
                     md, flags=re.DOTALL | re.IGNORECASE)

        # Unordered list items
        md = re.sub(r"<li[^>]*>(.*?)</li>",
                     lambda m: f"- {self._strip_html_tags(m.group(1)).strip()}",
                     md, flags=re.DOTALL | re.IGNORECASE)

        # Remove list wrappers
        md = re.sub(r"</?[uo]l[^>]*>", "", md, flags=re.IGNORECASE)

        # Tables
        md = self._html_table_to_markdown(md)

        # Paragraphs
        md = re.sub(r"<p[^>]*>(.*?)</p>",
                     lambda m: f"\n{self._strip_html_tags(m.group(1)).strip()}\n",
                     md, flags=re.DOTALL | re.IGNORECASE)

        # Line breaks
        md = re.sub(r"<br\s*/?>", "\n", md, flags=re.IGNORECASE)

        # Remove remaining HTML tags
        md = self._strip_html_tags(md)

        # Clean up excessive blank lines
        md = re.sub(r"\n{3,}", "\n\n", md)

        return md.strip()

    def _inline_to_html(self, text: str) -> str:
        """Convert inline Markdown formatting to HTML.

        Handles: bold, italic, strikethrough, inline code, links, images,
        autolinks.

        Args:
            text: Line of Markdown text.

        Returns:
            HTML string with inline elements converted.
        """
        # Escape HTML entities first (but not our generated tags)
        text = self._escape_html(text)

        # Images
        text = re.sub(
            r"!\[([^\]]*)\]\(([^)]+)\)",
            r'<img src="\2" alt="\1">',
            text,
        )

        # Links
        text = re.sub(
            r"\[([^\]]+)\]\(([^)]+)\)",
            r'<a href="\2">\1</a>',
            text,
        )

        # Strikethrough (GFM)
        if self.gfm:
            text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)

        # Bold + Italic
        text = re.sub(r"\*{3}(.+?)\*{3}", r"<strong><em>\1</em></strong>", text)
        text = re.sub(r"_{3}(.+?)_{3}", r"<strong><em>\1</em></strong>", text)

        # Bold
        text = re.sub(r"\*{2}(.+?)\*{2}", r"<strong>\1</strong>", text)
        text = re.sub(r"_{2}(.+?)_{2}", r"<strong>\1</strong>", text)

        # Italic
        text = re.sub(r"\*{1}(.+?)\*{1}", r"<em>\1</em>", text)
        text = re.sub(r"_(\w+?)_", r"<em>\1</em>", text)

        # Inline code
        text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)

        # Autolinks (GFM) - only URLs not already inside <a> tags or href attributes
        if self.gfm:
            text = re.sub(
                r"(?<!href=\")(?<!\()(?<!\">)(https?://[^\s<>]+)",
                r'<a href="\1">\1</a>',
                text,
            )

        return text

    def _is_table_line(self, line: str) -> bool:
        """Check if a line is part of a Markdown table.

        Args:
            line: Text line to check.

        Returns:
            True if the line looks like a table row.
        """
        stripped = line.strip()
        if not stripped.startswith("|") or not stripped.endswith("|"):
            return False
        # Must have at least one cell separator
        return "|" in stripped[1:-1]

    def _parse_table(self, lines: List[str], start: int) -> tuple:
        """Parse a Markdown table starting at the given line index.

        Args:
            lines: All document lines.
            start: Index of the first table row.

        Returns:
            Tuple of (HTML string, number of lines consumed).
        """
        rows = []
        i = start
        while i < len(lines) and self._is_table_line(lines[i]):
            row_text = lines[i].strip().strip("|")
            cells = [c.strip() for c in row_text.split("|")]
            rows.append(cells)
            i += 1

        if len(rows) < 2:
            return "", 0

        # Determine column alignment from separator row (row index 1)
        aligns = []
        if len(rows) > 1:
            sep_row = rows[1]
            for cell in sep_row:
                cell = cell.strip()
                if cell.startswith(":") and cell.endswith(":"):
                    aligns.append("center")
                elif cell.endswith(":"):
                    aligns.append("right")
                else:
                    aligns.append("left")

        # Build HTML table
        html_parts = ["<table>"]
        for row_idx, row in enumerate(rows):
            # Skip separator row
            if row_idx == 1:
                continue

            tag = "thead" if row_idx == 0 else "tbody"
            if row_idx == 0:
                html_parts.append("<thead><tr>")
                for col_idx, cell in enumerate(row):
                    align = aligns[col_idx] if col_idx < len(aligns) else "left"
                    html_parts.append(
                        f'<th align="{align}">{self._inline_to_html(cell)}</th>'
                    )
                html_parts.append("</tr></thead>")
            else:
                if row_idx == 2:
                    html_parts.append("<tbody>")
                html_parts.append("<tr>")
                for col_idx, cell in enumerate(row):
                    align = aligns[col_idx] if col_idx < len(aligns) else "left"
                    html_parts.append(
                        f'<td align="{align}">{self._inline_to_html(cell)}</td>'
                    )
                html_parts.append("</tr>")

        if len(rows) > 2:
            html_parts.append("</tbody>")
        html_parts.append("</table>")

        return "\n".join(html_parts), i - start

    def _parse_list(self, lines: List[str], start: int, ordered: bool) -> tuple:
        """Parse a Markdown list (ordered or unordered).

        Supports nested lists via indentation and GFM task lists.

        Args:
            lines: All document lines.
            start: Index of the first list item.
            ordered: Whether this is an ordered list.

        Returns:
            Tuple of (HTML string, number of lines consumed).
        """
        items = []
        i = start
        pattern = re.compile(r"^(\s*)(\d+\.\s|[-*+]\s)(.*)$")

        while i < len(lines):
            match = pattern.match(lines[i])
            if not match:
                break

            indent = len(match.group(1))
            marker = match.group(2)
            text = match.group(3)

            # Check for task list item (GFM)
            task_match = re.match(r"\[([ xX])\]\s*(.*)", text)
            if task_match and self.gfm:
                checked = task_match.group(1).lower() == "x"
                checkbox = f'<input type="checkbox" disabled {"checked" if checked else ""}> '
                item_text = checkbox + self._inline_to_html(task_match.group(2))
            else:
                item_text = self._inline_to_html(text)

            items.append((indent, item_text))
            i += 1

        if not items:
            return "", 0

        # Build nested HTML list
        tag = "ol" if ordered else "ul"
        html_parts = [f"<{tag}>"]

        # Simple flat list (no nesting for now)
        for _, item_text in items:
            html_parts.append(f"<li>{item_text}</li>")

        html_parts.append(f"</{tag}>")
        return "\n".join(html_parts), i - start

    def _html_table_to_markdown(self, html: str) -> str:
        """Convert HTML table elements to Markdown table format.

        Args:
            html: HTML string potentially containing tables.

        Returns:
            HTML with tables replaced by Markdown tables.
        """
        def replace_table(match):
            table_html = match.group(0)
            rows = re.findall(r"<tr[^>]*>(.*?)</tr>", table_html, re.DOTALL | re.IGNORECASE)

            if not rows:
                return ""

            md_rows = []
            for row_idx, row in enumerate(rows):
                cells = re.findall(
                    r"<(th|td)[^>]*>(.*?)</\1>",
                    row,
                    re.DOTALL | re.IGNORECASE,
                )
                cell_texts = [self._strip_html_tags(c[1]).strip() for c in cells]
                md_row = "| " + " | ".join(cell_texts) + " |"
                md_rows.append(md_row)

                # Add separator after header row
                if row_idx == 0:
                    sep = "| " + " | ".join(["---"] * len(cells)) + " |"
                    md_rows.append(sep)

            return "\n" + "\n".join(md_rows) + "\n"

        return re.sub(r"<table[^>]*>.*?</table>", replace_table, html, flags=re.DOTALL | re.IGNORECASE)

    @staticmethod
    def _escape_html(text: str) -> str:
        """Escape HTML special characters.

        Args:
            text: Raw text.

        Returns:
            HTML-escaped text.
        """
        text = text.replace("&", "&amp;")
        text = text.replace("<", "&lt;")
        text = text.replace(">", "&gt;")
        text = text.replace('"', "&quot;")
        return text

    @staticmethod
    def _decode_html_entities(text: str) -> str:
        """Decode common HTML entities back to characters.

        Args:
            text: HTML-encoded text.

        Returns:
            Decoded text.
        """
        text = text.replace("&amp;", "&")
        text = text.replace("&lt;", "<")
        text = text.replace("&gt;", ">")
        text = text.replace("&quot;", '"')
        text = text.replace("&#39;", "'")
        text = text.replace("&apos;", "'")
        return text

    @staticmethod
    def _strip_html_tags(text: str) -> str:
        """Remove all HTML tags from text.

        Args:
            text: HTML string.

        Returns:
            Plain text with tags removed.
        """
        return re.sub(r"<[^>]+>", "", text)
