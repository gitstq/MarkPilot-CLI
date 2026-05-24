"""
Markdown intelligent analysis module.

Provides comprehensive analysis of Markdown files including:
- Structure parsing (headings, paragraphs, code blocks, tables, links, images)
- Word/character/paragraph statistics
- Broken link detection (local file references)
- SEO scoring based on heading structure, meta descriptions, keyword density
"""

import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class HeadingInfo:
    """Represents a single heading in a Markdown document."""

    level: int
    text: str
    line_number: int
    slug: str = ""


@dataclass
class LinkInfo:
    """Represents a link or image reference in a Markdown document."""

    text: str
    url: str
    line_number: int
    is_image: bool = False
    title: str = ""


@dataclass
class CodeBlockInfo:
    """Represents a fenced code block in a Markdown document."""

    language: str
    line_start: int
    line_end: int
    line_count: int


@dataclass
class TableInfo:
    """Represents a Markdown table."""

    row_count: int
    col_count: int
    line_number: int
    has_header: bool = True


@dataclass
class AnalysisResult:
    """Complete analysis result for a Markdown document."""

    filepath: str = ""
    # Statistics
    total_lines: int = 0
    total_chars: int = 0
    total_words: int = 0
    paragraph_count: int = 0
    heading_count: int = 0
    link_count: int = 0
    image_count: int = 0
    code_block_count: int = 0
    table_count: int = 0
    # Structure
    headings: List[HeadingInfo] = field(default_factory=list)
    links: List[LinkInfo] = field(default_factory=list)
    code_blocks: List[CodeBlockInfo] = field(default_factory=list)
    tables: List[TableInfo] = field(default_factory=list)
    # Link checking
    broken_links: List[LinkInfo] = field(default_factory=list)
    # SEO
    seo_score: float = 0.0
    seo_details: Dict[str, str] = field(default_factory=dict)


class MarkdownAnalyzer:
    """Analyzes Markdown files and produces structured reports."""

    # Regex patterns for Markdown elements
    HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$")
    LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
    IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
    CODE_FENCE_RE = re.compile(r"^```(\w*)")
    CODE_FENCE_CLOSE_RE = re.compile(r"^```\s*$")
    TABLE_ROW_RE = re.compile(r"^\|(.+)\|$")
    TABLE_SEPARATOR_RE = re.compile(r"^\|[\s\-:|]+\|$")
    FRONT_MATTER_RE = re.compile(r"^---\s*$")
    BLANK_LINE_RE = re.compile(r"^\s*$")
    HTML_TAG_RE = re.compile(r"<[^>]+>")

    # Chinese character pattern for word counting
    CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")

    def __init__(self, base_dir: Optional[str] = None):
        """Initialize analyzer with an optional base directory for link resolution.

        Args:
            base_dir: Base directory for resolving relative file links.
                      Defaults to the directory of the file being analyzed.
        """
        self.base_dir = base_dir or os.getcwd()

    def analyze_file(self, filepath: str) -> AnalysisResult:
        """Analyze a Markdown file and return comprehensive results.

        Args:
            filepath: Path to the Markdown file.

        Returns:
            AnalysisResult with all statistics and findings.
        """
        filepath = os.path.abspath(filepath)
        file_dir = os.path.dirname(filepath)
        # Temporarily set base_dir for link checking
        original_base = self.base_dir
        self.base_dir = file_dir

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
        except (IOError, OSError) as e:
            raise ValueError(f"Cannot read file '{filepath}': {e}")

        result = self.analyze_content(content)
        result.filepath = filepath

        # Check links
        result.broken_links = self._check_links(result.links)

        # Compute SEO score
        result.seo_score, result.seo_details = self._compute_seo_score(result, content)

        self.base_dir = original_base
        return result

    def analyze_content(self, content: str) -> AnalysisResult:
        """Analyze Markdown content string.

        Args:
            content: Raw Markdown content.

        Returns:
            AnalysisResult with statistics and structure.
        """
        result = AnalysisResult()
        lines = content.split("\n")
        result.total_lines = len(lines) if content else 0
        result.total_chars = len(content)
        result.total_words = self._count_words(content)

        in_code_block = False
        code_lang = ""
        code_start = 0
        in_front_matter = False
        front_matter_lines = 0
        in_paragraph = False

        for i, line in enumerate(lines, start=1):
            # Handle front matter
            if not in_code_block and self.FRONT_MATTER_RE.match(line):
                if not in_front_matter:
                    in_front_matter = True
                    front_matter_lines = 1
                    continue
                else:
                    in_front_matter = False
                    continue

            if in_front_matter:
                front_matter_lines += 1
                continue

            # Handle code fences
            if not in_code_block:
                fence_match = self.CODE_FENCE_RE.match(line)
                if fence_match:
                    in_code_block = True
                    code_lang = fence_match.group(1) or ""
                    code_start = i
                    continue
            else:
                if self.CODE_FENCE_CLOSE_RE.match(line):
                    in_code_block = False
                    result.code_blocks.append(CodeBlockInfo(
                        language=code_lang,
                        line_start=code_start,
                        line_end=i,
                        line_count=i - code_start + 1,
                    ))
                    result.code_block_count += 1
                continue

            # Skip blank lines for paragraph detection
            if self.BLANK_LINE_RE.match(line):
                if in_paragraph:
                    result.paragraph_count += 1
                    in_paragraph = False
                continue

            # Headings (not paragraphs)
            heading_match = self.HEADING_RE.match(line)
            if heading_match:
                if in_paragraph:
                    result.paragraph_count += 1
                    in_paragraph = False
                level = len(heading_match.group(1))
                text = heading_match.group(2).strip()
                slug = self._slugify(text)
                result.headings.append(HeadingInfo(
                    level=level,
                    text=text,
                    line_number=i,
                    slug=slug,
                ))
                result.heading_count += 1
                continue

            # Skip non-paragraph structural elements (but still extract links/images)
            stripped = line.strip()
            is_pure_link = bool(self.LINK_RE.fullmatch(stripped))
            is_pure_image = bool(self.IMAGE_RE.fullmatch(stripped))
            is_structural = (
                line.startswith(">") or
                re.match(r"^(\s*)[-*+]\s", line) or
                re.match(r"^(\s*)\d+\.\s", line) or
                self.TABLE_ROW_RE.match(line) or
                re.match(r"^(\*{3,}|-{3,}|_{3,})\s*$", line) or
                is_pure_link or is_pure_image
            )
            if is_structural:
                if in_paragraph:
                    result.paragraph_count += 1
                    in_paragraph = False

            # Images (check before links since images contain link syntax)
            for img_match in self.IMAGE_RE.finditer(line):
                result.links.append(LinkInfo(
                    text=img_match.group(1),
                    url=img_match.group(2).strip(),
                    line_number=i,
                    is_image=True,
                ))
                result.image_count += 1

            # Links (non-image)
            # Remove image matches first to avoid double counting
            link_line = self.IMAGE_RE.sub("", line)
            for link_match in self.LINK_RE.finditer(link_line):
                result.links.append(LinkInfo(
                    text=link_match.group(1),
                    url=link_match.group(2).strip(),
                    line_number=i,
                    is_image=False,
                ))
                result.link_count += 1

            if is_structural:
                continue

            in_paragraph = True

        # Count paragraphs if file doesn't end with blank line
        if in_paragraph:
            result.paragraph_count += 1

        # Detect tables (consecutive table rows)
        self._detect_tables(lines, result)

        return result

    def _detect_tables(self, lines: List[str], result: AnalysisResult) -> None:
        """Detect and count tables in the document.

        Args:
            lines: List of document lines.
            result: AnalysisResult to update with table info.
        """
        in_table = False
        table_start = 0
        row_count = 0
        col_count = 0
        has_separator = False

        for i, line in enumerate(lines, start=1):
            if self.TABLE_ROW_RE.match(line):
                if not in_table:
                    in_table = True
                    table_start = i
                    row_count = 0
                    col_count = 0
                    has_separator = False

                row_count += 1
                # Count columns (number of | separators)
                cells = [c.strip() for c in line.strip("|").split("|")]
                col_count = max(col_count, len(cells))

                if self.TABLE_SEPARATOR_RE.match(line):
                    has_separator = True
            else:
                if in_table:
                    # Table ended
                    if row_count >= 2 and has_separator:
                        result.tables.append(TableInfo(
                            row_count=row_count - 2,  # Exclude header and separator rows
                            col_count=col_count,
                            line_number=table_start,
                            has_header=has_separator,
                        ))
                        result.table_count += 1
                    in_table = False

        # Handle table at end of file
        if in_table and row_count >= 2 and has_separator:
            result.tables.append(TableInfo(
                row_count=row_count - 2,
                col_count=col_count,
                line_number=table_start,
                has_header=has_separator,
            ))
            result.table_count += 1

    def _check_links(self, links: List[LinkInfo]) -> List[LinkInfo]:
        """Check local file references for broken links.

        Only checks file:// and relative path references.
        HTTP/HTTPS URLs are not checked (would require network).

        Args:
            links: List of LinkInfo objects to check.

        Returns:
            List of broken LinkInfo objects.
        """
        broken = []
        for link in links:
            url = link.url.strip()
            # Skip HTTP URLs, anchors, and empty links
            if url.startswith(("http://", "https://", "mailto:", "#", "javascript:")):
                continue
            if not url:
                continue

            # Resolve relative path
            full_path = os.path.normpath(os.path.join(self.base_dir, url))

            # Remove fragment identifier
            if "#" in full_path:
                full_path = full_path.split("#")[0]

            if full_path and not os.path.exists(full_path):
                broken.append(link)

        return broken

    def _compute_seo_score(self, result: AnalysisResult, content: str) -> Tuple[float, Dict[str, str]]:
        """Compute an SEO score for the Markdown document.

        Scoring criteria:
        - Has H1 title (0-20 points)
        - Proper heading hierarchy (0-20 points)
        - Has meta description (front matter description) (0-15 points)
        - Document length (0-15 points)
        - Has links (0-10 points)
        - Has images with alt text (0-10 points)
        - Keyword density in headings (0-10 points)

        Args:
            result: AnalysisResult with document statistics.
            content: Raw Markdown content.

        Returns:
            Tuple of (score 0-100, details dict).
        """
        score = 0.0
        details = {}

        # 1. Has H1 title (0-20)
        h1_headings = [h for h in result.headings if h.level == 1]
        if len(h1_headings) == 1:
            score += 20
            details["title"] = "Good: Exactly one H1 title"
        elif len(h1_headings) > 1:
            score += 5
            details["title"] = "Warning: Multiple H1 titles found"
        else:
            score += 0
            details["title"] = "Missing: No H1 title"

        # 2. Heading hierarchy (0-20)
        if result.headings:
            hierarchy_ok = True
            prev_level = 0
            for h in result.headings:
                if h.level > prev_level + 1 and prev_level > 0:
                    hierarchy_ok = False
                    break
                prev_level = h.level

            if hierarchy_ok:
                score += 20
                details["hierarchy"] = "Good: Proper heading hierarchy"
            else:
                score += 5
                details["hierarchy"] = "Warning: Heading levels skip (e.g., H1 -> H3)"
        else:
            details["hierarchy"] = "No headings found"

        # 3. Meta description from front matter (0-15)
        has_description = bool(re.search(
            r"^---\s*\n.*?description:\s*.+",
            content,
            re.MULTILINE | re.DOTALL,
        ))
        if has_description:
            score += 15
            details["meta_description"] = "Good: Front matter description found"
        else:
            details["meta_description"] = "Missing: No front matter description"

        # 4. Document length (0-15)
        word_count = result.total_words
        if word_count >= 300:
            score += 15
            details["length"] = f"Good: {word_count} words"
        elif word_count >= 100:
            score += 10
            details["length"] = f"Acceptable: {word_count} words (recommended: 300+)"
        elif word_count >= 30:
            score += 5
            details["length"] = f"Short: {word_count} words"
        else:
            details["length"] = f"Very short: {word_count} words"

        # 5. Has links (0-10)
        external_links = [l for l in result.links if not l.is_image
                          and l.url.startswith(("http://", "https://"))]
        if len(external_links) >= 3:
            score += 10
            details["links"] = f"Good: {len(external_links)} external links"
        elif len(external_links) >= 1:
            score += 5
            details["links"] = f"Acceptable: {len(external_links)} external links"
        else:
            details["links"] = "Missing: No external links"

        # 6. Has images with alt text (0-10)
        images_with_alt = [l for l in result.links if l.is_image and l.text.strip()]
        if result.image_count > 0:
            if len(images_with_alt) == result.image_count:
                score += 10
                details["images"] = f"Good: All {result.image_count} images have alt text"
            else:
                score += 5
                missing = result.image_count - len(images_with_alt)
                details["images"] = f"Warning: {missing} image(s) missing alt text"
        else:
            details["images"] = "No images found"

        # 7. Keyword density (0-10) - check if first H1 words appear in content
        if h1_headings:
            title_words = set(re.findall(r"\w+", h1_headings[0].text.lower()))
            # Filter out common stop words
            stop_words = {"the", "a", "an", "is", "are", "was", "were", "in", "on",
                          "at", "to", "for", "of", "and", "or", "but", "with", "by"}
            title_words -= stop_words
            if title_words:
                content_lower = content.lower()
                keyword_hits = sum(1 for w in title_words if content_lower.count(w) > 1)
                ratio = keyword_hits / len(title_words)
                if ratio >= 0.5:
                    score += 10
                    details["keywords"] = "Good: Title keywords appear in content"
                elif ratio >= 0.2:
                    score += 5
                    details["keywords"] = "Fair: Some title keywords appear in content"
                else:
                    details["keywords"] = "Weak: Title keywords rarely appear in content"
            else:
                details["keywords"] = "Title too short for keyword analysis"
        else:
            details["keywords"] = "No title for keyword analysis"

        return min(score, 100.0), details

    def _count_words(self, content: str) -> int:
        """Count words in content, handling both CJK and Latin text.

        CJK characters are counted individually as words.
        Latin words are counted by whitespace splitting.

        Args:
            content: Text content.

        Returns:
            Estimated word count.
        """
        # Count CJK characters
        cjk_count = len(self.CJK_CHAR_RE.findall(content))

        # Remove CJK characters and count remaining words
        latin_text = self.CJK_CHAR_RE.sub(" ", content)
        # Remove Markdown syntax for more accurate word count
        latin_text = re.sub(r"[#*`\[\]()>|_~\-]", " ", latin_text)
        latin_words = [w for w in latin_text.split() if len(w) > 0]

        return cjk_count + len(latin_words)

    @staticmethod
    def _slugify(text: str) -> str:
        """Convert heading text to a URL-friendly slug.

        Args:
            text: Heading text.

        Returns:
            Slug string.
        """
        text = text.lower().strip()
        text = re.sub(r"[^\w\s-]", "", text)
        text = re.sub(r"[\s_]+", "-", text)
        text = re.sub(r"-+", "-", text)
        return text.strip("-")

    def generate_summary(self, result: AnalysisResult) -> str:
        """Generate a human-readable summary of the analysis.

        Args:
            result: AnalysisResult to summarize.

        Returns:
            Formatted summary string.
        """
        lines = [
            f"File: {result.filepath}",
            f"Lines: {result.total_lines} | Words: {result.total_words} | Characters: {result.total_chars}",
            f"Headings: {result.heading_count} | Paragraphs: {result.paragraph_count}",
            f"Links: {result.link_count} | Images: {result.image_count} | Code Blocks: {result.code_block_count} | Tables: {result.table_count}",
        ]

        if result.broken_links:
            lines.append(f"\nBroken Links ({len(result.broken_links)}):")
            for bl in result.broken_links:
                lines.append(f"  Line {bl.line_number}: {bl.url}")

        lines.append(f"\nSEO Score: {result.seo_score:.1f}/100")
        for key, detail in result.seo_details.items():
            lines.append(f"  {key}: {detail}")

        return "\n".join(lines)
