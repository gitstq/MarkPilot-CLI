"""
Unit tests for the Markdown enhancer module.

Tests cover:
- TOC generation and insertion
- Heading normalization
- Heading hierarchy fixing
- Link normalization
- Formatting fixes
- Front matter management
- Combined enhancement pipeline
"""

import os
import tempfile

import pytest

from markpilot.enhancer import MarkdownEnhancer


class TestTocGeneration:
    """Tests for Table of Contents generation."""

    def setup_method(self):
        """Set up test fixtures."""
        self.enhancer = MarkdownEnhancer()

    def test_basic_toc(self):
        """Test basic TOC generation."""
        content = "# Title\n\n## Section 1\n\n## Section 2\n\n### Subsection"
        toc = self.enhancer.generate_toc(content)

        assert "## Table of Contents" in toc
        assert "Section 1" in toc
        assert "Section 2" in toc
        assert "Subsection" in toc

    def test_toc_max_depth(self):
        """Test TOC with max depth limit."""
        content = "# Title\n\n## Section\n\n### Sub\n\n#### Deep"
        toc = self.enhancer.generate_toc(content, max_depth=2)

        assert "Section" in toc
        assert "Sub" not in toc
        assert "Deep" not in toc

    def test_toc_empty(self):
        """Test TOC generation with no headings."""
        content = "Just some text without headings."
        toc = self.enhancer.generate_toc(content)

        assert toc == ""

    def test_toc_slug_format(self):
        """Test that TOC links use proper slug format."""
        content = "# Hello World Test"
        toc = self.enhancer.generate_toc(content)

        assert "#hello-world-test" in toc

    def test_toc_indentation(self):
        """Test TOC indentation levels."""
        content = "# Title\n\n## Level 2\n\n### Level 3"
        toc = self.enhancer.generate_toc(content, indent=4)

        lines = toc.split("\n")
        # Level 2 should be indented more than level 1
        l1_line = [l for l in lines if "Title" in l][0]
        l2_line = [l for l in lines if "Level 2" in l][0]
        l3_line = [l for l in lines if "Level 3" in l][0]

        assert len(l1_line) < len(l2_line) < len(l3_line)

    def test_insert_toc_after_h1(self):
        """Test TOC insertion after the first H1."""
        content = "# Title\n\n## Section 1\n\n## Section 2"
        result = self.enhancer.insert_toc(content)

        assert "## Table of Contents" in result
        # TOC should appear after the H1
        title_idx = result.index("# Title")
        toc_idx = result.index("## Table of Contents")
        assert toc_idx > title_idx

    def test_insert_toc_with_front_matter(self):
        """Test TOC insertion with front matter."""
        content = (
            "---\n"
            "title: Test\n"
            "---\n\n"
            "# Title\n\n"
            "## Section 1\n\n"
            "## Section 2"
        )
        result = self.enhancer.insert_toc(content)

        assert "## Table of Contents" in result
        # TOC should be after front matter and H1
        lines = result.split("\n")
        fm_end = 0
        for i, line in enumerate(lines):
            if line.strip() == "---" and i > 0:
                fm_end = i
                break
        toc_line = next(i for i, l in enumerate(lines) if "Table of Contents" in l)
        assert toc_line > fm_end


class TestHeadingNormalization:
    """Tests for heading level normalization."""

    def setup_method(self):
        """Set up test fixtures."""
        self.enhancer = MarkdownEnhancer()

    def test_normalize_upward(self):
        """Test normalizing headings that start too deep."""
        content = "### Section\n\n#### Subsection\n\n##### Detail"
        result = self.enhancer.normalize_headings(content, base_level=1)

        assert "# Section" in result
        assert "## Subsection" in result
        assert "### Detail" in result

    def test_normalize_downward(self):
        """Test normalizing headings that start too shallow."""
        content = "# Title\n\n## Section"
        result = self.enhancer.normalize_headings(content, base_level=3)

        assert "### Title" in result
        assert "#### Section" in result

    def test_no_headings(self):
        """Test normalization with no headings."""
        content = "Just text"
        result = self.enhancer.normalize_headings(content)

        assert result == "Just text"

    def test_clamp_levels(self):
        """Test that heading levels are clamped to 1-6."""
        content = "#### A\n\n##### B\n\n###### C\n\n####### D"
        result = self.enhancer.normalize_headings(content, base_level=1)

        # Level 7 should be clamped to 6
        assert "####### D" not in result


class TestHeadingHierarchyFix:
    """Tests for heading hierarchy fixing."""

    def setup_method(self):
        """Set up test fixtures."""
        self.enhancer = MarkdownEnhancer()

    def test_fix_skipped_levels(self):
        """Test fixing skipped heading levels."""
        content = "# Title\n\n### Skip to H3\n\n#### H4"
        result = self.enhancer.fix_heading_hierarchy(content)

        lines = result.split("\n")
        headings = [l for l in lines if l.startswith("#")]
        assert headings[0] == "# Title"
        assert headings[1] == "## Skip to H3"  # Adjusted from H3 to H2
        assert headings[2] == "### H4"  # Adjusted from H4 to H3

    def test_proper_hierarchy_unchanged(self):
        """Test that proper hierarchy is not changed."""
        content = "# H1\n\n## H2\n\n### H3\n\n## H2 again"
        result = self.enhancer.fix_heading_hierarchy(content)

        assert "# H1" in result
        assert "## H2" in result
        assert "### H3" in result


class TestLinkNormalization:
    """Tests for link format normalization."""

    def setup_method(self):
        """Set up test fixtures."""
        self.enhancer = MarkdownEnhancer()

    def test_normalize_link_whitespace(self):
        """Test that whitespace in links is trimmed."""
        content = "[link]( https://example.com )"
        result = self.enhancer.normalize_links(content)

        assert "[link](https://example.com)" in result

    def test_normalize_image_whitespace(self):
        """Test that whitespace in images is trimmed."""
        content = "![alt text ]( image.png )"
        result = self.enhancer.normalize_links(content)

        assert "![alt text](image.png)" in result

    def test_lowercase_urls(self):
        """Test URL lowercasing option."""
        content = "[Link](HTTPS://Example.COM)"
        result = self.enhancer.normalize_links(content, lowercase_url=True)

        assert "[Link](https://example.com)" in result

    def test_no_lowercase_urls(self):
        """Test that URLs are not lowercased by default."""
        content = "[Link](HTTPS://Example.COM)"
        result = self.enhancer.normalize_links(content)

        assert "HTTPS://Example.COM" in result


class TestFormattingFixes:
    """Tests for common formatting fixes."""

    def setup_method(self):
        """Set up test fixtures."""
        self.enhancer = MarkdownEnhancer()

    def test_remove_trailing_whitespace(self):
        """Test removal of trailing whitespace."""
        content = "Line with spaces   \nAnother line\t"
        result = self.enhancer.fix_formatting(content)

        assert "Line with spaces" in result
        assert "   " not in result

    def test_collapse_blank_lines(self):
        """Test collapsing multiple blank lines."""
        content = "Para 1\n\n\n\n\nPara 2"
        result = self.enhancer.fix_formatting(content)

        assert "Para 1\n\nPara 2" in result

    def test_normalize_list_markers(self):
        """Test normalizing unordered list markers to dash."""
        content = "* Item 1\n+ Item 2\n- Item 3"
        result = self.enhancer.fix_formatting(content)

        lines = result.split("\n")
        list_lines = [l for l in lines if l.strip().startswith("- ")]
        assert len(list_lines) == 3

    def test_fix_heading_without_space(self):
        """Test fixing headings missing space after marker."""
        content = "##No Space\n###Also No Space"
        result = self.enhancer.fix_formatting(content)

        assert "## No Space" in result
        assert "### Also No Space" in result

    def test_fix_list_without_space(self):
        """Test fixing list items missing space after marker."""
        content = "-item without space\n*another one"
        result = self.enhancer.fix_formatting(content)

        assert "- item without space" in result
        assert "- another one" in result

    def test_trailing_newline(self):
        """Test that output ends with a single newline."""
        content = "Hello"
        result = self.enhancer.fix_formatting(content)

        assert result.endswith("\n")
        assert not result.endswith("\n\n")


class TestFrontMatter:
    """Tests for front matter management."""

    def setup_method(self):
        """Set up test fixtures."""
        self.enhancer = MarkdownEnhancer()

    def test_add_front_matter(self):
        """Test adding front matter to a document."""
        content = "# Title\n\nContent here."
        result = self.enhancer.add_front_matter(content, title="My Title")

        assert result.startswith("---\n")
        assert "title: My Title" in result
        assert "# Title" in result

    def test_add_front_matter_with_all_fields(self):
        """Test adding front matter with all fields."""
        content = "# Title"
        result = self.enhancer.add_front_matter(
            content,
            title="Test",
            description="A test doc",
            author="John",
            tags=["python", "markdown"],
        )

        assert "title: Test" in result
        assert "description: A test doc" in result
        assert "author: John" in result
        assert "python" in result
        assert "markdown" in result

    def test_update_existing_front_matter(self):
        """Test updating existing front matter preserves existing keys."""
        content = (
            "---\n"
            "title: Old Title\n"
            "author: Jane\n"
            "---\n\n"
            "# Content"
        )
        result = self.enhancer.add_front_matter(content, title="New Title")

        assert "title: New Title" in result
        assert "author: Jane" in result  # Preserved

    def test_remove_front_matter(self):
        """Test removing front matter."""
        content = (
            "---\n"
            "title: Test\n"
            "---\n\n"
            "# Real Content"
        )
        result = self.enhancer.remove_front_matter(content)

        assert not result.startswith("---")
        assert "# Real Content" in result

    def test_remove_front_matter_none(self):
        """Test removing front matter when none exists."""
        content = "# Title\n\nContent"
        result = self.enhancer.remove_front_matter(content)

        assert "# Title" in result

    def test_default_date(self):
        """Test that date defaults to today."""
        from datetime import date

        content = "# Title"
        result = self.enhancer.add_front_matter(content, title="Test")

        today = date.today().isoformat()
        assert today in result


class TestEnhancePipeline:
    """Tests for the combined enhancement pipeline."""

    def setup_method(self):
        """Set up test fixtures."""
        self.enhancer = MarkdownEnhancer()

    def test_no_enhancements(self):
        """Test that no-op enhancement returns original content."""
        content = "# Title\n\nContent."
        result = self.enhancer.enhance(content)
        assert result == content

    def test_combined_enhancements(self):
        """Test applying multiple enhancements."""
        content = (
            "##No Space\n\n"
            "* List 1\n\n"
            "Para 1\n\n\n\n\n"
            "Para 2\n\n"
            "## Section"
        )
        result = self.enhancer.enhance(
            content,
            fix_formatting=True,
            normalize_headings=True,
        )

        # Formatting should be fixed (##No Space -> ## No Space)
        # Then normalize_headings shifts ## down to # (base_level=1)
        assert "# No Space" in result
        assert "- List 1" in result
        # Multiple blank lines should be collapsed
        assert "\n\n\n" not in result
        # Headings should be normalized (starts at H2, so base becomes H1)
        assert "# No Space" in result

    def test_full_enhancement(self):
        """Test full enhancement with all options."""
        content = (
            "##No Space\n\n"
            "Some content about testing.\n\n"
            "* List 1\n\n"
            "## Section"
        )
        result = self.enhancer.enhance(
            content,
            generate_toc=True,
            normalize_headings=True,
            fix_formatting=True,
            normalize_links=True,
            add_front_matter=True,
            title="Test Doc",
        )

        assert "## Table of Contents" in result
        assert "# No Space" in result
        assert "- List 1" in result
        assert "title: Test Doc" in result
        assert "---" in result
