"""
Markdown enhancement tools.

Provides utilities for enhancing Markdown documents:
- Automatic Table of Contents (TOC) generation
- Heading level normalization
- Link format standardization
- Common formatting fixes
- Front matter management
"""

import re
from typing import Dict, List, Optional, Tuple


class MarkdownEnhancer:
    """Enhances and fixes Markdown documents."""

    HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$")
    LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
    IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
    FRONT_MATTER_RE = re.compile(r"^---[ \t]*\n(.*?)\n---[ \t]*\n", re.DOTALL)

    def __init__(self):
        """Initialize the enhancer."""
        pass

    def generate_toc(self, content: str, max_depth: int = 3, indent: int = 2) -> str:
        """Generate a Table of Contents from Markdown headings.

        Args:
            content: Raw Markdown content.
            max_depth: Maximum heading level to include (1-6).
            indent: Number of spaces per indentation level.

        Returns:
            TOC as a Markdown string.
        """
        headings = []
        for line in content.split("\n"):
            match = self.HEADING_RE.match(line)
            if match:
                level = len(match.group(1))
                text = match.group(2).strip()
                slug = self._slugify(text)
                headings.append((level, text, slug))

        if not headings:
            return ""

        toc_lines = ["## Table of Contents\n"]
        for level, text, slug in headings:
            if level > max_depth:
                continue
            spaces = " " * indent * (level - 1)
            toc_lines.append(f"{spaces}- [{text}](#{slug})")

        return "\n".join(toc_lines)

    def insert_toc(self, content: str, max_depth: int = 3) -> str:
        """Insert a TOC after the first H1 heading (or at the top).

        Args:
            content: Raw Markdown content.
            max_depth: Maximum heading depth for TOC.

        Returns:
            Modified Markdown content with TOC inserted.
        """
        toc = self.generate_toc(content, max_depth=max_depth)
        if not toc:
            return content

        lines = content.split("\n")

        # Find insertion point: after first H1 or after front matter
        insert_idx = 0
        has_front_matter = False

        # Check for front matter
        if lines and lines[0].strip() == "---":
            for i in range(1, len(lines)):
                if lines[i].strip() == "---":
                    insert_idx = i + 1
                    has_front_matter = True
                    break

        # Find first H1 after front matter
        start = insert_idx
        for i in range(start, len(lines)):
            match = self.HEADING_RE.match(lines[i])
            if match and len(match.group(1)) == 1:
                insert_idx = i + 1
                break
            # If we hit content before H1, insert at top
            if lines[i].strip() and not match:
                break

        # Insert TOC with blank lines
        lines.insert(insert_idx, "")
        lines.insert(insert_idx + 1, toc)
        lines.insert(insert_idx + 2, "")

        return "\n".join(lines)

    def normalize_headings(self, content: str, base_level: int = 1) -> str:
        """Normalize heading levels to start from a base level.

        Ensures headings follow a proper hierarchy without skipping levels.
        Shifts all headings so the minimum level becomes base_level.

        Args:
            content: Raw Markdown content.
            base_level: Target base level (default: 1).

        Returns:
            Content with normalized headings.
        """
        lines = content.split("\n")
        # Broader regex to match any heading (1+ # characters)
        any_heading_re = re.compile(r"^(#{1,})\s+(.+)$")

        # Find minimum heading level
        min_level = 100
        for line in lines:
            match = any_heading_re.match(line)
            if match:
                level = len(match.group(1))
                min_level = min(min_level, level)

        if min_level == 100:
            return content  # No headings

        shift = base_level - min_level

        result = []
        for line in lines:
            match = any_heading_re.match(line)
            if match:
                old_level = len(match.group(1))
                new_level = max(1, min(6, old_level + shift))
                result.append(f"{'#' * new_level} {match.group(2)}")
            else:
                result.append(line)

        return "\n".join(result)

    def fix_heading_hierarchy(self, content: str) -> str:
        """Fix heading hierarchy to ensure no level skipping.

        For example, if H1 is followed by H3, the H3 becomes H2.

        Args:
            content: Raw Markdown content.

        Returns:
            Content with fixed heading hierarchy.
        """
        lines = content.split("\n")
        result = []
        expected_level = 1

        for line in lines:
            match = self.HEADING_RE.match(line)
            if match:
                actual_level = len(match.group(1))
                text = match.group(2)

                # If this heading skips levels, adjust down
                if actual_level > expected_level:
                    actual_level = expected_level

                result.append(f"{'#' * actual_level} {text}")
                expected_level = actual_level + 1
            else:
                # Reset expected level on non-heading content
                # (but only if we've seen at least one heading)
                if line.strip() and result:
                    # Don't reset - headings can appear anywhere
                    pass
                result.append(line)

        return "\n".join(result)

    def normalize_links(self, content: str, lowercase_url: bool = False) -> str:
        """Normalize link formats in the document.

        - Ensures consistent spacing in link syntax
        - Optionally lowercases URLs
        - Removes trailing whitespace from URLs

        Args:
            content: Raw Markdown content.
            lowercase_url: Whether to lowercase link URLs.

        Returns:
            Content with normalized links.
        """
        def fix_link(match):
            text = match.group(1).strip()
            url = match.group(2).strip()
            if lowercase_url:
                url = url.lower()
            return f"[{text}]({url})"

        def fix_image(match):
            alt = match.group(1).strip()
            url = match.group(2).strip()
            if lowercase_url:
                url = url.lower()
            return f"![{alt}]({url})"

        result = self.IMAGE_RE.sub(fix_image, content)
        result = self.LINK_RE.sub(fix_link, result)
        return result

    def fix_formatting(self, content: str) -> str:
        """Fix common Markdown formatting issues.

        Fixes:
        - Multiple consecutive blank lines (reduced to 2)
        - Trailing whitespace on lines
        - Inconsistent list markers (unified to '-')
        - Missing space after list markers
        - Missing space after heading markers
        - Inconsistent header underline style

        Args:
            content: Raw Markdown content.

        Returns:
            Content with fixed formatting.
        """
        lines = content.split("\n")
        result = []
        prev_blank = False
        blank_count = 0

        for line in lines:
            # Remove trailing whitespace
            line = line.rstrip()

            # Collapse multiple blank lines (max 1 blank line between content)
            if not line.strip():
                blank_count += 1
                if blank_count <= 1:
                    result.append("")
                continue
            else:
                blank_count = 0

            # Fix missing space after heading marker
            heading_match = self.HEADING_RE.match(line)
            if heading_match:
                result.append(line)
                continue

            # Fix heading without space: "##Title" -> "## Title"
            heading_fix = re.match(r"^(#{1,6})([^ #\s].*)$", line)
            if heading_fix:
                result.append(f"{heading_fix.group(1)} {heading_fix.group(2)}")
                continue

            # Fix unordered list markers: normalize to '-'
            list_match = re.match(r"^(\s*)[*+]\s+(.*)$", line)
            if list_match:
                result.append(f"{list_match.group(1)}- {list_match.group(2)}")
                continue

            # Fix missing space after list marker: "-item" -> "- item"
            list_fix = re.match(r"^(\s*)[-*+](\S.*)$", line)
            if list_fix:
                result.append(f"{list_fix.group(1)}- {list_fix.group(2)}")
                continue

            # Fix ordered list: ensure period and space
            ol_fix = re.match(r"^(\s*)(\d+)[.)]\s*(.*)$", line)
            if ol_fix:
                result.append(f"{ol_fix.group(1)}{ol_fix.group(2)}. {ol_fix.group(3)}")
                continue

            result.append(line)

        # Remove leading/trailing blank lines
        while result and not result[0].strip():
            result.pop(0)
        while result and not result[-1].strip():
            result.pop()

        return "\n".join(result) + "\n"

    def add_front_matter(
        self,
        content: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        author: Optional[str] = None,
        date: Optional[str] = None,
        tags: Optional[List[str]] = None,
        extra: Optional[Dict[str, str]] = None,
    ) -> str:
        """Add or update YAML front matter to a Markdown document.

        If front matter already exists, merges new values with existing ones.
        Existing keys not specified here are preserved.

        Args:
            content: Raw Markdown content.
            title: Document title.
            description: Document description.
            author: Author name.
            date: Date string (defaults to today).
            tags: List of tag strings.
            extra: Additional key-value pairs.

        Returns:
            Content with front matter.
        """
        import yaml
        from datetime import date as date_type

        # Parse existing front matter
        existing_fm = {}
        body = content
        fm_match = self.FRONT_MATTER_RE.match(content)
        if fm_match:
            try:
                existing_fm = yaml.safe_load(fm_match.group(1)) or {}
            except Exception:
                existing_fm = {}
            body = content[fm_match.end():].strip()

        # Build new front matter
        if title is not None:
            existing_fm["title"] = title
        if description is not None:
            existing_fm["description"] = description
        if author is not None:
            existing_fm["author"] = author
        if date is not None:
            existing_fm["date"] = date
        elif "date" not in existing_fm:
            existing_fm["date"] = date_type.today().isoformat()
        if tags is not None:
            existing_fm["tags"] = tags
        if extra is not None:
            existing_fm.update(extra)

        # Generate YAML front matter
        fm_yaml = yaml.dump(existing_fm, default_flow_style=False, allow_unicode=True, sort_keys=False)
        return f"---\n{fm_yaml}---\n\n{body}"

    def remove_front_matter(self, content: str) -> str:
        """Remove YAML front matter from a Markdown document.

        Args:
            content: Raw Markdown content.

        Returns:
            Content without front matter.
        """
        fm_match = self.FRONT_MATTER_RE.match(content)
        if fm_match:
            return content[fm_match.end():].strip() + "\n"
        return content

    def enhance(
        self,
        content: str,
        generate_toc: bool = False,
        normalize_headings: bool = False,
        fix_formatting: bool = False,
        normalize_links: bool = False,
        add_front_matter: bool = False,
        title: Optional[str] = None,
    ) -> str:
        """Apply multiple enhancements in sequence.

        Args:
            content: Raw Markdown content.
            generate_toc: Whether to generate and insert a TOC.
            normalize_headings: Whether to normalize heading levels.
            fix_formatting: Whether to fix common formatting issues.
            normalize_links: Whether to normalize link formats.
            add_front_matter: Whether to add front matter.
            title: Title for front matter (if add_front_matter is True).

        Returns:
            Enhanced Markdown content.
        """
        result = content

        if fix_formatting:
            result = self.fix_formatting(result)

        if normalize_headings:
            result = self.normalize_headings(result)

        if normalize_links:
            result = self.normalize_links(result)

        if add_front_matter:
            result = self.add_front_matter(result, title=title)

        if generate_toc:
            result = self.insert_toc(result)

        return result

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
