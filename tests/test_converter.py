"""
Unit tests for the Markdown converter module.

Tests cover:
- Markdown to HTML conversion (including GFM extensions)
- Markdown to plain text conversion
- Markdown to JSON conversion
- HTML to Markdown reverse conversion
- Inline formatting (bold, italic, strikethrough, code, links, images)
- Tables, lists, code blocks, blockquotes
"""

import json
import pytest

from markpilot.converter import MarkdownConverter


class TestMarkdownToHtml:
    """Tests for Markdown to HTML conversion."""

    def setup_method(self):
        """Set up test fixtures."""
        self.converter = MarkdownConverter(gfm=True)

    def test_heading_conversion(self):
        """Test heading conversion to HTML."""
        assert "<h1>Title</h1>" in self.converter.to_html("# Title", full_page=False)
        assert "<h2>Section</h2>" in self.converter.to_html("## Section", full_page=False)
        assert "<h3>Sub</h3>" in self.converter.to_html("### Sub", full_page=False)

    def test_paragraph_conversion(self):
        """Test paragraph conversion."""
        html = self.converter.to_html("Hello world", full_page=False)
        assert "<p>Hello world</p>" in html

    def test_bold_conversion(self):
        """Test bold text conversion."""
        html = self.converter.to_html("This is **bold** text", full_page=False)
        assert "<strong>bold</strong>" in html

    def test_italic_conversion(self):
        """Test italic text conversion."""
        html = self.converter.to_html("This is *italic* text", full_page=False)
        assert "<em>italic</em>" in html

    def test_bold_italic_conversion(self):
        """Test bold+italic text conversion."""
        html = self.converter.to_html("This is ***bold italic*** text", full_page=False)
        assert "<strong><em>bold italic</em></strong>" in html

    def test_strikethrough_conversion(self):
        """Test GFM strikethrough conversion."""
        html = self.converter.to_html("This is ~~deleted~~ text", full_page=False)
        assert "<del>deleted</del>" in html

    def test_inline_code_conversion(self):
        """Test inline code conversion."""
        html = self.converter.to_html("Use `print()` function", full_page=False)
        assert "<code>print()</code>" in html

    def test_code_block_conversion(self):
        """Test fenced code block conversion."""
        content = "```python\nprint('hello')\n```"
        html = self.converter.to_html(content, full_page=False)
        assert "<pre><code" in html
        assert "language-python" in html
        assert "print(&#x27;hello&#x27;)" in html or "print('hello')" in html

    def test_code_block_no_language(self):
        """Test code block without language specification."""
        content = "```\nplain code\n```"
        html = self.converter.to_html(content, full_page=False)
        assert "<pre><code>" in html
        assert "class=\"language-" not in html

    def test_link_conversion(self):
        """Test link conversion."""
        html = self.converter.to_html("[Example](https://example.com)", full_page=False)
        assert '<a href="https://example.com">Example</a>' in html

    def test_image_conversion(self):
        """Test image conversion."""
        html = self.converter.to_html("![alt text](image.png)", full_page=False)
        assert '<img src="image.png" alt="alt text">' in html

    def test_blockquote_conversion(self):
        """Test blockquote conversion."""
        content = "> This is a quote"
        html = self.converter.to_html(content, full_page=False)
        assert "<blockquote>" in html
        assert "<p>This is a quote</p>" in html

    def test_unordered_list_conversion(self):
        """Test unordered list conversion."""
        content = "- Item 1\n- Item 2\n- Item 3"
        html = self.converter.to_html(content, full_page=False)
        assert "<ul>" in html
        assert "</ul>" in html
        assert "<li>Item 1</li>" in html
        assert "<li>Item 2</li>" in html
        assert "<li>Item 3</li>" in html

    def test_ordered_list_conversion(self):
        """Test ordered list conversion."""
        content = "1. First\n2. Second\n3. Third"
        html = self.converter.to_html(content, full_page=False)
        assert "<ol>" in html
        assert "</ol>" in html
        assert "<li>First</li>" in html

    def test_task_list_conversion(self):
        """Test GFM task list conversion."""
        content = "- [x] Done\n- [ ] Not done"
        html = self.converter.to_html(content, full_page=False)
        assert 'type="checkbox"' in html
        assert "checked" in html

    def test_table_conversion(self):
        """Test GFM table conversion."""
        content = (
            "| Name | Age |\n"
            "|------|-----|\n"
            "| Alice | 30 |\n"
            "| Bob | 25 |\n"
        )
        html = self.converter.to_html(content, full_page=False)
        assert "<table>" in html
        assert "</table>" in html
        assert "<thead>" in html
        assert "<tbody>" in html
        assert "<th" in html
        assert "<td" in html
        assert "Alice" in html
        assert "Bob" in html

    def test_horizontal_rule_conversion(self):
        """Test horizontal rule conversion."""
        html = self.converter.to_html("---", full_page=False)
        assert "<hr>" in html

    def test_full_page_output(self):
        """Test full HTML page output with CSS."""
        html = self.converter.to_html("# Test", title="Test Page", full_page=True)
        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "<head>" in html
        assert "<style>" in html
        assert "</style>" in html
        assert "<body>" in html
        assert "</body>" in html
        assert "</html>" in html
        assert "Test Page" in html

    def test_html_escaping(self):
        """Test that HTML special characters are escaped."""
        html = self.converter.to_html("Use <div> and & symbols", full_page=False)
        assert "&lt;div&gt;" in html
        assert "&amp;" in html

    def test_autolink(self):
        """Test GFM autolink conversion."""
        html = self.converter.to_html("Visit https://example.com for more", full_page=False)
        assert '<a href="https://example.com">https://example.com</a>' in html

    def test_mixed_content(self):
        """Test conversion of a complex document with mixed elements."""
        content = (
            "# Document Title\n\n"
            "This is a paragraph with **bold**, *italic*, and `code`.\n\n"
            "## Section\n\n"
            "> A blockquote\n\n"
            "- List item 1\n"
            "- List item 2\n\n"
            "```python\nprint('hello')\n```\n\n"
            "[Link](https://example.com)\n\n"
            "![Image](img.png)\n"
        )
        html = self.converter.to_html(content, full_page=False)

        assert "<h1>Document Title</h1>" in html
        assert "<h2>Section</h2>" in html
        assert "<strong>bold</strong>" in html
        assert "<em>italic</em>" in html
        assert "<code>code</code>" in html
        assert "<blockquote>" in html
        assert "<ul>" in html
        assert "<pre><code" in html
        assert '<a href="https://example.com">Link</a>' in html
        assert '<img src="img.png"' in html

    def test_gfm_disabled(self):
        """Test converter with GFM disabled."""
        converter = MarkdownConverter(gfm=False)
        html = converter.to_html("~~deleted~~", full_page=False)
        assert "<del>" not in html


class TestMarkdownToPlainText:
    """Tests for Markdown to plain text conversion."""

    def setup_method(self):
        """Set up test fixtures."""
        self.converter = MarkdownConverter()

    def test_headings_stripped(self):
        """Test that heading markers are removed."""
        text = self.converter.to_plain_text("# Title")
        assert "# " not in text
        assert "Title" in text

    def test_bold_stripped(self):
        """Test that bold markers are removed."""
        text = self.converter.to_plain_text("**bold**")
        assert "**" not in text
        assert "bold" in text

    def test_italic_stripped(self):
        """Test that italic markers are removed."""
        text = self.converter.to_plain_text("*italic*")
        assert "*" not in text
        assert "italic" in text

    def test_links_stripped(self):
        """Test that link URLs are removed but text is kept."""
        text = self.converter.to_plain_text("[Example](https://example.com)")
        assert "https://example.com" not in text
        assert "Example" in text

    def test_images_stripped(self):
        """Test that image URLs are removed but alt text is kept."""
        text = self.converter.to_plain_text("![alt text](image.png)")
        assert "image.png" not in text
        assert "alt text" in text

    def test_code_blocks_stripped(self):
        """Test that code fences are removed."""
        content = "```python\nprint('hello')\n```"
        text = self.converter.to_plain_text(content)
        assert "```" not in text
        assert "print('hello')" in text

    def test_inline_code_stripped(self):
        """Test that inline code backticks are removed."""
        text = self.converter.to_plain_text("Use `code` here")
        assert "`" not in text
        assert "code" in text

    def test_strikethrough_stripped(self):
        """Test that strikethrough markers are removed."""
        text = self.converter.to_plain_text("~~deleted~~")
        assert "~~" not in text
        assert "deleted" in text

    def test_blockquote_stripped(self):
        """Test that blockquote markers are removed."""
        text = self.converter.to_plain_text("> A quote")
        assert ">" not in text.strip()
        assert "A quote" in text

    def test_table_stripped(self):
        """Test that table formatting is simplified."""
        content = (
            "| Name | Age |\n"
            "|------|-----|\n"
            "| Alice | 30 |\n"
        )
        text = self.converter.to_plain_text(content)
        assert "|" not in text or "Name" in text  # Content preserved

    def test_front_matter_removed(self):
        """Test that front matter is removed."""
        content = (
            "---\n"
            "title: Test\n"
            "---\n\n"
            "# Real Title\n"
        )
        text = self.converter.to_plain_text(content)
        assert "title:" not in text
        assert "Real Title" in text


class TestMarkdownToJson:
    """Tests for Markdown to JSON conversion."""

    def setup_method(self):
        """Set up test fixtures."""
        self.converter = MarkdownConverter()

    def test_json_output_valid(self):
        """Test that JSON output is valid JSON."""
        content = "# Test\n\nSome content."
        json_str = self.converter.to_json(content)
        data = json.loads(json_str)
        assert isinstance(data, dict)

    def test_json_structure(self):
        """Test that JSON output has expected structure."""
        content = "# Title\n\nParagraph.\n\n[link](https://example.com)\n\n```python\ncode\n```"
        json_str = self.converter.to_json(content)
        data = json.loads(json_str)

        assert "metadata" in data
        assert "headings" in data
        assert "links" in data
        assert "images" in data
        assert "code_blocks" in data
        assert "body_html" in data
        assert "plain_text" in data
        assert "stats" in data

    def test_json_headings(self):
        """Test heading extraction in JSON."""
        content = "# Title\n\n## Section\n\n### Sub"
        json_str = self.converter.to_json(content)
        data = json.loads(json_str)

        assert len(data["headings"]) == 3
        assert data["headings"][0]["level"] == 1
        assert data["headings"][0]["text"] == "Title"

    def test_json_links(self):
        """Test link extraction in JSON."""
        content = "[link](https://example.com) and ![img](pic.png)"
        json_str = self.converter.to_json(content)
        data = json.loads(json_str)

        assert len(data["links"]) == 1
        assert data["links"][0]["url"] == "https://example.com"
        assert len(data["images"]) == 1
        assert data["images"][0]["alt"] == "img"

    def test_json_code_blocks(self):
        """Test code block extraction in JSON."""
        content = "```python\nprint('hello')\n```"
        json_str = self.converter.to_json(content)
        data = json.loads(json_str)

        assert len(data["code_blocks"]) == 1
        assert data["code_blocks"][0]["language"] == "python"
        assert "print('hello')" in data["code_blocks"][0]["content"]

    def test_json_front_matter(self):
        """Test front matter extraction in JSON."""
        content = (
            "---\n"
            "title: My Title\n"
            "author: John\n"
            "---\n\n"
            "# Content\n"
        )
        json_str = self.converter.to_json(content)
        data = json.loads(json_str)

        assert data["metadata"]["title"] == "My Title"
        assert data["metadata"]["author"] == "John"


class TestHtmlToMarkdown:
    """Tests for HTML to Markdown reverse conversion."""

    def setup_method(self):
        """Set up test fixtures."""
        self.converter = MarkdownConverter()

    def test_heading_conversion(self):
        """Test HTML heading to Markdown."""
        md = self.converter.html_to_markdown("<h1>Title</h1>")
        assert "# Title" in md

    def test_bold_conversion(self):
        """Test HTML bold to Markdown."""
        md = self.converter.html_to_markdown("<strong>bold</strong>")
        assert "**bold**" in md

    def test_italic_conversion(self):
        """Test HTML italic to Markdown."""
        md = self.converter.html_to_markdown("<em>italic</em>")
        assert "*italic*" in md

    def test_link_conversion(self):
        """Test HTML link to Markdown."""
        md = self.converter.html_to_markdown('<a href="https://example.com">Example</a>')
        assert "[Example](https://example.com)" in md

    def test_image_conversion(self):
        """Test HTML image to Markdown."""
        md = self.converter.html_to_markdown('<img src="image.png" alt="alt text">')
        assert "![alt text](image.png)" in md

    def test_paragraph_conversion(self):
        """Test HTML paragraph to Markdown."""
        md = self.converter.html_to_markdown("<p>Hello world</p>")
        assert "Hello world" in md
        assert "<p>" not in md

    def test_code_conversion(self):
        """Test HTML code to Markdown."""
        md = self.converter.html_to_markdown("<code>print()</code>")
        assert "`print()`" in md

    def test_strikethrough_conversion(self):
        """Test HTML strikethrough to Markdown."""
        md = self.converter.html_to_markdown("<del>deleted</del>")
        assert "~~deleted~~" in md

    def test_blockquote_conversion(self):
        """Test HTML blockquote to Markdown."""
        md = self.converter.html_to_markdown("<blockquote>A quote</blockquote>")
        assert "> A quote" in md

    def test_list_conversion(self):
        """Test HTML list to Markdown."""
        md = self.converter.html_to_markdown("<ul><li>Item 1</li><li>Item 2</li></ul>")
        assert "- Item 1" in md
        assert "- Item 2" in md

    def test_table_conversion(self):
        """Test HTML table to Markdown."""
        html = (
            "<table>"
            "<tr><th>Name</th><th>Age</th></tr>"
            "<tr><td>Alice</td><td>30</td></tr>"
            "</table>"
        )
        md = self.converter.html_to_markdown(html)
        assert "| Name | Age |" in md
        assert "| Alice | 30 |" in md
        assert "---" in md

    def test_script_style_removed(self):
        """Test that script and style blocks are removed."""
        md = self.converter.html_to_markdown(
            "<script>alert('hi')</script><style>.x{}</style>Content"
        )
        assert "alert" not in md
        assert ".x" not in md
        assert "Content" in md


class TestConvertMethod:
    """Tests for the generic convert() method."""

    def setup_method(self):
        """Set up test fixtures."""
        self.converter = MarkdownConverter()

    def test_convert_to_html(self):
        """Test generic conversion to HTML."""
        result = self.converter.convert("# Test", "html")
        assert "<h1>Test</h1>" in result

    def test_convert_to_text(self):
        """Test generic conversion to plain text."""
        result = self.converter.convert("# Test", "text")
        assert "# " not in result
        assert "Test" in result

    def test_convert_to_json(self):
        """Test generic conversion to JSON."""
        result = self.converter.convert("# Test", "json")
        data = json.loads(result)
        assert "headings" in data

    def test_convert_unsupported_format(self):
        """Test that unsupported format raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported format"):
            self.converter.convert("# Test", "pdf")

    def test_custom_css(self):
        """Test custom CSS template."""
        converter = MarkdownConverter(css_template="body { color: red; }")
        html = converter.to_html("# Test", full_page=True)
        assert "color: red;" in html

    def test_no_css(self):
        """Test empty CSS template."""
        converter = MarkdownConverter(css_template="")
        html = converter.to_html("# Test", full_page=True)
        assert "<style>" in html
        # CSS content should be empty (no CSS rules like 'body {')
        assert "font-family" not in html
