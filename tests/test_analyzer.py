"""
Unit tests for the Markdown analyzer module.

Tests cover:
- Content analysis (headings, links, images, code blocks, tables, paragraphs)
- Word counting (including CJK characters)
- Broken link detection
- SEO scoring
- Summary generation
"""

import os
import tempfile

import pytest

from markpilot.analyzer import (
    AnalysisResult,
    CodeBlockInfo,
    HeadingInfo,
    LinkInfo,
    MarkdownAnalyzer,
    TableInfo,
)


class TestMarkdownAnalyzer:
    """Tests for the MarkdownAnalyzer class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.analyzer = MarkdownAnalyzer()

    def test_empty_content(self):
        """Test analysis of empty content."""
        result = self.analyzer.analyze_content("")
        assert result.total_lines == 0
        assert result.total_words == 0
        assert result.heading_count == 0
        assert result.link_count == 0
        assert result.image_count == 0
        assert result.code_block_count == 0
        assert result.table_count == 0

    def test_headings_detection(self):
        """Test detection of heading levels."""
        content = "# Title\n\n## Section\n\n### Subsection\n\n#### Deep"
        result = self.analyzer.analyze_content(content)

        assert result.heading_count == 4
        assert len(result.headings) == 4
        assert result.headings[0].level == 1
        assert result.headings[0].text == "Title"
        assert result.headings[1].level == 2
        assert result.headings[2].level == 3
        assert result.headings[3].level == 4

    def test_links_detection(self):
        """Test detection of links and images."""
        content = (
            "# Test\n\n"
            "Check [this link](https://example.com) and [another](/page).\n\n"
            "Here is an image: ![alt text](image.png)\n\n"
            "And another: ![logo](/assets/logo.png)"
        )
        result = self.analyzer.analyze_content(content)

        assert result.link_count == 2
        assert result.image_count == 2
        assert len(result.links) == 4

        # Verify link details
        non_image_links = [l for l in result.links if not l.is_image]
        assert len(non_image_links) == 2
        assert non_image_links[0].url == "https://example.com"
        assert non_image_links[1].url == "/page"

        image_links = [l for l in result.links if l.is_image]
        assert len(image_links) == 2
        assert image_links[0].text == "alt text"
        assert image_links[1].url == "/assets/logo.png"

    def test_code_blocks_detection(self):
        """Test detection of fenced code blocks."""
        content = (
            "# Test\n\n"
            "```python\n"
            "def hello():\n"
            "    print('hello')\n"
            "```\n\n"
            "```javascript\n"
            "console.log('hi');\n"
            "```\n\n"
            "```\n"
            "plain text\n"
            "```\n"
        )
        result = self.analyzer.analyze_content(content)

        assert result.code_block_count == 3
        assert len(result.code_blocks) == 3
        assert result.code_blocks[0].language == "python"
        assert result.code_blocks[0].line_count == 4
        assert result.code_blocks[1].language == "javascript"
        assert result.code_blocks[2].language == ""  # No language specified

    def test_table_detection(self):
        """Test detection of Markdown tables."""
        content = (
            "# Test\n\n"
            "| Header 1 | Header 2 | Header 3 |\n"
            "|----------|----------|----------|\n"
            "| Cell 1   | Cell 2   | Cell 3   |\n"
            "| Cell 4   | Cell 5   | Cell 6   |\n"
        )
        result = self.analyzer.analyze_content(content)

        assert result.table_count == 1
        assert len(result.tables) == 1
        assert result.tables[0].row_count == 2  # Data rows (excluding separator)
        assert result.tables[0].col_count == 3
        assert result.tables[0].has_header is True

    def test_paragraph_counting(self):
        """Test paragraph counting."""
        content = (
            "# Title\n\n"
            "First paragraph with some text.\n\n"
            "Second paragraph here.\n\n"
            "Third one."
        )
        result = self.analyzer.analyze_content(content)

        assert result.paragraph_count == 3

    def test_word_counting_latin(self):
        """Test word counting for Latin text."""
        content = "This is a test document with several words."
        result = self.analyzer.analyze_content(content)

        assert result.total_words == 8

    def test_word_counting_cjk(self):
        """Test word counting for CJK (Chinese) text."""
        content = "这是一段中文测试文本"
        result = self.analyzer.analyze_content(content)

        # Each CJK character counts as one word
        assert result.total_words == 10

    def test_word_counting_mixed(self):
        """Test word counting for mixed CJK/Latin text."""
        content = "Hello world 你好世界"
        result = self.analyzer.analyze_content(content)

        # 2 Latin words + 4 CJK characters
        assert result.total_words == 6

    def test_front_matter_parsing(self):
        """Test that front matter is skipped in analysis."""
        content = (
            "---\n"
            "title: Test\n"
            "description: A test file\n"
            "---\n\n"
            "# Real Title\n\n"
            "Some content here."
        )
        result = self.analyzer.analyze_content(content)

        # Should only count the H1, not any headings in front matter
        assert result.heading_count == 1
        assert result.headings[0].text == "Real Title"

    def test_slugify(self):
        """Test heading slug generation."""
        assert MarkdownAnalyzer._slugify("Hello World") == "hello-world"
        assert MarkdownAnalyzer._slugify("Test 123") == "test-123"
        assert MarkdownAnalyzer._slugify("  Extra  Spaces  ") == "extra-spaces"
        assert MarkdownAnalyzer._slugify("Special!@#Chars") == "specialchars"

    def test_broken_link_detection(self):
        """Test detection of broken local file links."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a test file with a reference to a non-existent file
            test_file = os.path.join(tmpdir, "test.md")
            with open(test_file, "w") as f:
                f.write("# Test\n\n[broken](nonexistent.md)\n[working](test.md)\n[external](https://example.com)\n")

            analyzer = MarkdownAnalyzer(base_dir=tmpdir)
            result = analyzer.analyze_file(test_file)

            # Should detect the broken link but not the working one or external
            broken_urls = [bl.url for bl in result.broken_links]
            assert "nonexistent.md" in broken_urls
            assert "test.md" not in broken_urls
            assert "https://example.com" not in broken_urls

    def test_broken_link_with_anchor(self):
        """Test that anchor fragments are stripped before checking file existence."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "test.md")
            with open(test_file, "w") as f:
                f.write("# Test\n\n[anchor link](test.md#section)\n")

            analyzer = MarkdownAnalyzer(base_dir=tmpdir)
            result = analyzer.analyze_file(test_file)

            # test.md exists, so this should not be broken
            assert len(result.broken_links) == 0

    def test_seo_score_with_good_content(self):
        """Test SEO scoring with well-structured content."""
        content = (
            "---\n"
            "description: A comprehensive guide to Python testing\n"
            "---\n\n"
            "# Python Testing Guide\n\n"
            "This is a comprehensive guide about Python testing. "
            "Python testing is essential for software quality. "
            "We cover unit testing, integration testing, and more.\n\n"
            "## Unit Testing\n\n"
            "Unit tests verify individual components.\n\n"
            "## Integration Testing\n\n"
            "Integration tests verify component interactions.\n\n"
            "For more info, visit [pytest](https://pytest.org) "
            "or [unittest](https://docs.python.org/3/library/unittest.html).\n\n"
            "![Python logo](python.png)\n"
        )
        result = self.analyzer.analyze_content(content)
        score, details = self.analyzer._compute_seo_score(result, content)

        assert score > 50  # Should score reasonably well
        assert "title" in details
        assert "hierarchy" in details
        assert "meta_description" in details

    def test_seo_score_missing_elements(self):
        """Test SEO scoring with minimal content."""
        content = "Just some text without any structure."
        result = self.analyzer.analyze_content(content)
        score, details = self.analyzer._compute_seo_score(result, content)

        assert score < 50  # Should score poorly
        assert "Missing" in details.get("title", "")

    def test_generate_summary(self):
        """Test summary generation."""
        content = (
            "# Test Document\n\n"
            "A paragraph of text.\n\n"
            "## Section\n\n"
            "Another paragraph.\n\n"
            "[link](https://example.com)\n\n"
            "```python\nprint('hello')\n```\n"
        )
        result = self.analyzer.analyze_content(content)
        summary = self.analyzer.generate_summary(result)

        assert "Words:" in summary
        assert "Headings:" in summary
        assert "SEO Score:" in summary
        assert "Code Blocks:" in summary

    def test_analyze_file_not_found(self):
        """Test that analyzing a non-existent file raises ValueError."""
        with pytest.raises(ValueError, match="Cannot read file"):
            self.analyzer.analyze_file("/nonexistent/path/file.md")

    def test_inline_images_and_links(self):
        """Test that inline images and links on the same line are both detected."""
        content = "Check [link](https://example.com) and ![img](image.png) please."
        result = self.analyzer.analyze_content(content)

        assert result.link_count == 1
        assert result.image_count == 1

    def test_blockquote_detection(self):
        """Test that blockquotes are not counted as headings or paragraphs incorrectly."""
        content = (
            "# Title\n\n"
            "> This is a blockquote\n"
            "> with multiple lines.\n\n"
            "A normal paragraph."
        )
        result = self.analyzer.analyze_content(content)

        assert result.heading_count == 1
        assert result.paragraph_count == 1

    def test_task_list_items(self):
        """Test that task list items are parsed correctly."""
        content = (
            "# Tasks\n\n"
            "- [x] Completed task\n"
            "- [ ] Pending task\n"
            "- Another item\n"
        )
        result = self.analyzer.analyze_content(content)

        # Task lists are just list items, should be counted in paragraphs
        assert result.heading_count == 1

    def test_horizontal_rule(self):
        """Test that horizontal rules are recognized."""
        content = "# Title\n\nSome text\n\n---\n\nMore text\n\n***\n\nEnd"
        result = self.analyzer.analyze_content(content)

        assert result.heading_count == 1
        assert result.total_lines == 11

    def test_statistics_accuracy(self):
        """Test that basic statistics are accurate."""
        content = (
            "# Header\n\n"
            "Paragraph one.\n\n"
            "Paragraph two.\n\n"
            "Paragraph three.\n\n"
            "## Sub\n\n"
            "[link](url)\n\n"
            "![img](pic.png)\n\n"
            "```\ncode\n```\n"
        )
        result = self.analyzer.analyze_content(content)

        assert result.heading_count == 2
        # Links and images on their own lines are not counted as paragraphs
        assert result.paragraph_count == 3
        assert result.link_count == 1
        assert result.image_count == 1
        assert result.code_block_count == 1
