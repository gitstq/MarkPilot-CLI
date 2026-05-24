"""
CLI entry point for MarkPilot-CLI.

Provides a beautiful command-line interface using Click with subcommands:
- analyze: Analyze Markdown files
- convert: Convert between formats
- batch: Batch process multiple files
- enhance: Enhance Markdown documents
- template: Generate documents from templates
- serve: Start local preview server
"""

import os
import sys
from typing import Optional

import click

from . import __version__
from .analyzer import MarkdownAnalyzer
from .converter import MarkdownConverter
from .enhancer import MarkdownEnhancer
from .pipeline import BatchPipeline
from .templates import TemplateEngine


def _load_rich_table():
    """Lazily import rich.table.Table."""
    try:
        from rich.table import Table
        return Table
    except ImportError:
        return None


def _load_rich_console():
    """Lazily import rich.console.Console."""
    try:
        from rich.console import Console
        return Console()
    except ImportError:
        return None


# Global CLI options
def _common_options(func):
    """Decorator to add common options to CLI commands."""
    func = click.option(
        "-c", "--config",
        "config_path",
        default=None,
        help="Path to .markpilot.yaml config file.",
    )(func)
    return func


@click.group()
@click.version_option(version=__version__, prog_name="markpilot")
@click.option("-v", "--verbose", is_flag=True, help="Enable verbose output.")
def cli(verbose: bool):
    """MarkPilot-CLI - Lightweight Terminal AI Markdown Intelligent Processing Engine.

    A powerful command-line tool for analyzing, converting, enhancing,
    and managing Markdown documents.
    """
    pass


@cli.command()
@click.argument("filepath", type=click.Path(exists=True))
@click.option("--check-links", is_flag=True, default=True, help="Check for broken local links.")
@click.option("--no-links", is_flag=True, default=False, help="Skip link checking.")
@click.option("--seo", is_flag=True, default=True, help="Show SEO score.")
@click.option("--json", "output_json", is_flag=True, default=False, help="Output as JSON.")
@_common_options
def analyze(filepath: str, check_links: bool, no_links: bool, seo: bool, output_json: bool, config_path: Optional[str]):
    """Analyze a Markdown file and display statistics."""
    analyzer = MarkdownAnalyzer(base_dir=os.path.dirname(os.path.abspath(filepath)))

    try:
        result = analyzer.analyze_file(filepath)
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if no_links:
        result.broken_links = []

    if output_json:
        import json
        data = {
            "filepath": result.filepath,
            "stats": {
                "total_lines": result.total_lines,
                "total_chars": result.total_chars,
                "total_words": result.total_words,
                "paragraph_count": result.paragraph_count,
                "heading_count": result.heading_count,
                "link_count": result.link_count,
                "image_count": result.image_count,
                "code_block_count": result.code_block_count,
                "table_count": result.table_count,
            },
            "headings": [{"level": h.level, "text": h.text, "line": h.line_number} for h in result.headings],
            "broken_links": [{"text": bl.text, "url": bl.url, "line": bl.line_number} for bl in result.broken_links],
            "seo_score": result.seo_score,
            "seo_details": result.seo_details,
        }
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))
        return

    # Rich table output
    console = _load_rich_console()
    Table = _load_rich_table()

    if console and Table:
        # Statistics table
        stats_table = Table(title=f"Analysis: {os.path.basename(filepath)}", show_lines=True)
        stats_table.add_column("Metric", style="cyan", width=20)
        stats_table.add_column("Value", style="green", width=15)
        stats_table.add_row("Lines", str(result.total_lines))
        stats_table.add_row("Words", str(result.total_words))
        stats_table.add_row("Characters", str(result.total_chars))
        stats_table.add_row("Paragraphs", str(result.paragraph_count))
        stats_table.add_row("Headings", str(result.heading_count))
        stats_table.add_row("Links", str(result.link_count))
        stats_table.add_row("Images", str(result.image_count))
        stats_table.add_row("Code Blocks", str(result.code_block_count))
        stats_table.add_row("Tables", str(result.table_count))
        console.print(stats_table)

        # Headings table
        if result.headings:
            headings_table = Table(title="Document Structure", show_lines=False)
            headings_table.add_column("Level", style="cyan", width=8)
            headings_table.add_column("Heading", style="white")
            headings_table.add_column("Line", style="dim", width=8)
            for h in result.headings:
                prefix = "#" * h.level
                headings_table.add_row(f"H{h.level} {prefix}", h.text, str(h.line_number))
            console.print(headings_table)

        # SEO Score
        if seo:
            score_color = "green" if result.seo_score >= 70 else "yellow" if result.seo_score >= 40 else "red"
            console.print(f"\n[bold]SEO Score: [{score_color}]{result.seo_score:.1f}/100[/{score_color}][/bold]")
            for key, detail in result.seo_details.items():
                console.print(f"  [dim]{key}:[/dim] {detail}")

        # Broken links
        if result.broken_links:
            console.print(f"\n[bold red]Broken Links ({len(result.broken_links)}):[/bold red]")
            for bl in result.broken_links:
                console.print(f"  [red]Line {bl.line_number}:[/red] {bl.url}")
        elif check_links and not no_links:
            console.print("\n[green]No broken links found.[/green]")
    else:
        # Fallback to plain text output
        click.echo(analyzer.generate_summary(result))


@cli.command()
@click.argument("filepath", type=click.Path(exists=True))
@click.option("-f", "--format", "to_format", type=click.Choice(["html", "text", "json"]), default="html", help="Output format.")
@click.option("-o", "--output", "output_path", default=None, help="Output file path.")
@click.option("--css", default=None, help="Custom CSS file for HTML output.")
@click.option("--no-css", is_flag=True, default=False, help="Disable default CSS in HTML output.")
@click.option("--title", default=None, help="Page title for HTML output.")
@_common_options
def convert(filepath: str, to_format: str, output_path: Optional[str], css: Optional[str], no_css: bool, title: Optional[str], config_path: Optional[str]):
    """Convert a Markdown file to another format."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except IOError as e:
        click.echo(f"Error reading file: {e}", err=True)
        sys.exit(1)

    # Load custom CSS
    css_content = None
    if css:
        try:
            with open(css, "r", encoding="utf-8") as f:
                css_content = f.read()
        except IOError as e:
            click.echo(f"Error reading CSS file: {e}", err=True)
            sys.exit(1)

    if no_css:
        css_content = ""

    converter = MarkdownConverter(css_template=css_content)
    page_title = title or os.path.splitext(os.path.basename(filepath))[0]

    try:
        if to_format == "html":
            result = converter.to_html(content, title=page_title)
        elif to_format == "text":
            result = converter.to_plain_text(content)
        elif to_format == "json":
            result = converter.to_json(content)
        else:
            click.echo(f"Unsupported format: {to_format}", err=True)
            sys.exit(1)
    except Exception as e:
        click.echo(f"Conversion error: {e}", err=True)
        sys.exit(1)

    # Output result
    if output_path:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result)
        click.echo(f"Converted to {to_format}: {output_path}")
    else:
        click.echo(result)


@cli.command()
@click.argument("directory", type=click.Path(exists=True))
@click.option("-f", "--format", "to_format", type=click.Choice(["html", "text", "json"]), default="html", help="Conversion format.")
@click.option("-a", "--action", type=click.Choice(["analyze", "convert", "check-links"]), default="analyze", help="Batch action to perform.")
@click.option("-o", "--output-dir", default=None, help="Output directory for converted files.")
@click.option("-w", "--workers", default=4, help="Number of worker threads.")
@click.option("--no-recursive", is_flag=True, default=False, help="Do not scan directories recursively.")
@_common_options
def batch(directory: str, to_format: str, action: str, output_dir: Optional[str], workers: int, no_recursive: bool, config_path: Optional[str]):
    """Batch process Markdown files in a directory."""
    pipeline = BatchPipeline(workers=workers, recursive=not no_recursive)

    # Scan for files
    filepaths = pipeline.scan_directory(directory)
    if not filepaths:
        click.echo(f"No Markdown files found in '{directory}'.")
        return

    click.echo(f"Found {len(filepaths)} Markdown file(s).")

    if action == "analyze":
        result = pipeline.batch_analyze(filepaths, show_progress=True)
        click.echo(pipeline.generate_report(result))

        # Show summary with rich if available
        console = _load_rich_console()
        if console:
            for r in result.results:
                analysis = r["analysis"]
                console.print(f"  [cyan]{os.path.basename(r['filepath'])}[/cyan]: "
                              f"{analysis.total_words} words, {analysis.heading_count} headings, "
                              f"SEO: {analysis.seo_score:.0f}/100")

    elif action == "convert":
        result = pipeline.batch_convert(filepaths, to_format=to_format, output_dir=output_dir, show_progress=True)
        click.echo(pipeline.generate_report(result))

    elif action == "check-links":
        result = pipeline.batch_check_links(filepaths, show_progress=True)
        click.echo(pipeline.generate_report(result))

        # Show broken links
        console = _load_rich_console()
        total_broken = 0
        for r in result.results:
            if r["broken_links"]:
                total_broken += len(r["broken_links"])
                if console:
                    console.print(f"\n[bold red]{os.path.basename(r['filepath'])}[/bold red]:")
                    for bl in r["broken_links"]:
                        console.print(f"  [red]Line {bl.line_number}:[/red] {bl.url}")
                else:
                    click.echo(f"\n{os.path.basename(r['filepath'])}:")
                    for bl in r["broken_links"]:
                        click.echo(f"  Line {bl.line_number}: {bl.url}")

        if total_broken == 0:
            click.echo("\nNo broken links found!")


@cli.command()
@click.argument("filepath", type=click.Path(exists=True))
@click.option("-o", "--output", "output_path", default=None, help="Output file path. Default: overwrite in place.")
@click.option("--toc", is_flag=True, default=False, help="Generate and insert Table of Contents.")
@click.option("--toc-depth", default=3, help="Maximum heading depth for TOC (1-6).")
@click.option("--normalize-headings", is_flag=True, default=False, help="Normalize heading levels.")
@click.option("--fix-formatting", is_flag=True, default=False, help="Fix common formatting issues.")
@click.option("--normalize-links", is_flag=True, default=False, help="Normalize link formats.")
@click.option("--add-front-matter", is_flag=True, default=False, help="Add YAML front matter.")
@click.option("--title", default=None, help="Title for front matter.")
@click.option("--description", default=None, help="Description for front matter.")
@click.option("--author", default=None, help="Author for front matter.")
@_common_options
def enhance(
    filepath: str,
    output_path: Optional[str],
    toc: bool,
    toc_depth: int,
    normalize_headings: bool,
    fix_formatting: bool,
    normalize_links: bool,
    add_front_matter: bool,
    title: Optional[str],
    description: Optional[str],
    author: Optional[str],
    config_path: Optional[str],
):
    """Enhance a Markdown file with various improvements."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except IOError as e:
        click.echo(f"Error reading file: {e}", err=True)
        sys.exit(1)

    enhancer = MarkdownEnhancer()

    # Apply enhancements in order
    if fix_formatting:
        content = enhancer.fix_formatting(content)
    if normalize_headings:
        content = enhancer.normalize_headings(content)
    if normalize_links:
        content = enhancer.normalize_links(content)
    if add_front_matter:
        content = enhancer.add_front_matter(
            content, title=title, description=description, author=author
        )
    if toc:
        content = enhancer.insert_toc(content, max_depth=toc_depth)

    # Write output
    out = output_path or filepath
    with open(out, "w", encoding="utf-8") as f:
        f.write(content)

    actions = []
    if toc:
        actions.append("TOC generated")
    if normalize_headings:
        actions.append("headings normalized")
    if fix_formatting:
        actions.append("formatting fixed")
    if normalize_links:
        actions.append("links normalized")
    if add_front_matter:
        actions.append("front matter added")

    action_str = ", ".join(actions) if actions else "no changes"
    click.echo(f"Enhanced: {out} ({action_str})")


@cli.command()
@click.argument("name", required=False)
@click.option("-o", "--output", "output_path", default=None, help="Output file path.")
@click.option("--title", default=None, help="Project title.")
@click.option("--description", default=None, help="Project description.")
@click.option("--author", default=None, help="Author name.")
@click.option("--package-name", default=None, help="Python package name.")
@click.option("--license", "license_type", default="MIT", help="License type.")
@click.option("--list", "list_templates", is_flag=True, default=False, help="List available templates.")
@click.option("--from-file", default=None, help="Use a custom template file.")
@_common_options
def template(
    name: str,
    output_path: Optional[str],
    title: Optional[str],
    description: Optional[str],
    author: Optional[str],
    package_name: Optional[str],
    license_type: str,
    list_templates: bool,
    from_file: Optional[str],
    config_path: Optional[str],
):
    """Generate a document from a template."""
    engine = TemplateEngine()

    if list_templates:
        templates = engine.list_templates()
        console = _load_rich_console()
        Table = _load_rich_table()

        if console and Table:
            table = Table(title="Available Templates")
            table.add_column("Name", style="cyan")
            table.add_column("Description", style="white")
            table.add_column("Source", style="dim")
            for tname, tinfo in templates.items():
                table.add_row(tname, tinfo["description"], tinfo["source"])
            console.print(table)
        else:
            for tname, tinfo in templates.items():
                click.echo(f"  {tname}: {tinfo['description']} ({tinfo['source']})")
        return

    # Render template
    variables = {}
    if title:
        variables["title"] = title
    if description:
        variables["description"] = description
    if author:
        variables["author"] = author
    if package_name:
        variables["package_name"] = package_name
    if license_type:
        variables["license"] = license_type

    try:
        if from_file:
            result = engine.render_from_file(from_file, variables=variables)
        else:
            result = engine.render(name, variables=variables)
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    # Output
    if output_path:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)) if os.path.dirname(output_path) else ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(result)
        click.echo(f"Generated: {output_path}")
    else:
        click.echo(result)


@cli.command()
@click.argument("directory", type=click.Path(exists=True), default=".")
@click.option("--host", default="127.0.0.1", help="Host address to bind to.")
@click.option("-p", "--port", default=8080, type=int, help="Port number.")
@click.option("--no-browser", is_flag=True, default=False, help="Do not open browser automatically.")
@_common_options
def serve(directory: str, host: str, port: int, no_browser: bool, config_path: Optional[str]):
    """Start a local HTTP server to preview Markdown files."""
    from .server import start_server
    start_server(
        directory=directory,
        host=host,
        port=port,
        open_browser=not no_browser,
    )


def main():
    """Main entry point for the CLI."""
    cli()


if __name__ == "__main__":
    main()
