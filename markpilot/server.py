"""
Local HTTP server for Markdown preview.

Provides a simple HTTP server that renders Markdown files as HTML
and serves them for browser preview.
"""

import http.server
import os
import socketserver
import threading
import webbrowser
from typing import Optional

from .converter import MarkdownConverter


class MarkdownHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP request handler that serves Markdown files as HTML."""

    converter = MarkdownConverter()
    markdown_extensions = {".md", ".markdown", ".mdown", ".mkd"}

    def __init__(self, *args, serve_directory: Optional[str] = None, **kwargs):
        """Initialize the handler with an optional serve directory.

        Args:
            *args: Positional arguments for SimpleHTTPRequestHandler.
            serve_directory: Directory to serve files from.
            **kwargs: Keyword arguments for SimpleHTTPRequestHandler.
        """
        self.serve_directory = serve_directory
        super().__init__(*args, directory=serve_directory or ".", **kwargs)

    def do_GET(self):
        """Handle GET requests. Converts .md files to HTML on the fly."""
        # Translate path to filesystem path
        path = self.translate_path(self.path)

        # Check if the requested file is a Markdown file
        ext = os.path.splitext(path)[1].lower()
        if ext in self.markdown_extensions and os.path.isfile(path):
            self._serve_markdown_as_html(path)
        else:
            # Serve static files normally
            super().do_GET()

    def _serve_markdown_as_html(self, filepath: str):
        """Read a Markdown file, convert to HTML, and serve it.

        Args:
            filepath: Path to the Markdown file.
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()

            title = os.path.splitext(os.path.basename(filepath))[0]
            html_content = self.converter.to_html(content, title=title, full_page=True)

            # Send response
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_content.encode("utf-8"))))
            self.end_headers()
            self.wfile.write(html_content.encode("utf-8"))
        except Exception as e:
            self.send_error(500, f"Error converting Markdown: {e}")

    def log_message(self, format, *args):
        """Override to provide cleaner log output."""
        try:
            from rich import print as rprint
            rprint(f"[dim]  {self.address_string()} - {format % args}[/dim]")
        except ImportError:
            super().log_message(format, *args)


def start_server(
    directory: str = ".",
    host: str = "127.0.0.1",
    port: int = 8080,
    open_browser: bool = True,
) -> None:
    """Start a local HTTP server for Markdown preview.

    Args:
        directory: Directory to serve files from.
        host: Host address to bind to.
        port: Port number to listen on.
        open_browser: Whether to automatically open a browser.
    """
    directory = os.path.abspath(directory)

    if not os.path.isdir(directory):
        print(f"Error: Directory '{directory}' does not exist.")
        return

    handler = lambda *args, **kwargs: MarkdownHTTPRequestHandler(
        *args, serve_directory=directory, **kwargs
    )

    try:
        with socketserver.TCPServer((host, port), handler) as httpd:
            url = f"http://{host}:{port}"
            print(f"\n  MarkPilot Server started!")
            print(f"  Serving: {directory}")
            print(f"  URL:     {url}")
            print(f"  Press Ctrl+C to stop.\n")

            if open_browser:
                # Open browser in a separate thread to avoid blocking
                threading.Timer(0.5, webbrowser.open, args=(url,)).start()

            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\n  Server stopped.")
    except OSError as e:
        if e.errno == 98:  # Address already in use
            print(f"Error: Port {port} is already in use. Try a different port with --port.")
        else:
            print(f"Error: {e}")
