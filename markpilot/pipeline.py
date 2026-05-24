"""
Batch processing pipeline for Markdown files.

Provides parallel processing of multiple Markdown files with:
- Recursive directory scanning
- Multi-threaded processing
- Progress display with rich progress bars
- Batch analysis, conversion, link checking, and enhancement
- Comprehensive batch processing reports
"""

import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

from .analyzer import AnalysisResult, MarkdownAnalyzer
from .converter import MarkdownConverter
from .enhancer import MarkdownEnhancer


@dataclass
class BatchResult:
    """Result of a batch processing operation."""

    total_files: int = 0
    processed_files: int = 0
    failed_files: int = 0
    skipped_files: int = 0
    total_time: float = 0.0
    results: List[Dict] = field(default_factory=list)
    errors: List[Dict] = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        """Calculate the success rate of batch processing.

        Returns:
            Success rate as a percentage (0-100).
        """
        if self.total_files == 0:
            return 0.0
        return (self.processed_files / self.total_files) * 100


class BatchPipeline:
    """Batch processing pipeline for Markdown files."""

    DEFAULT_EXTENSIONS = {".md", ".markdown", ".mdown", ".mkd"}

    def __init__(self, workers: int = 4, recursive: bool = True):
        """Initialize the batch pipeline.

        Args:
            workers: Number of worker threads for parallel processing.
            recursive: Whether to scan directories recursively.
        """
        self.workers = workers
        self.recursive = recursive
        self.extensions = self.DEFAULT_EXTENSIONS

    def scan_directory(self, directory: str) -> List[str]:
        """Scan a directory for Markdown files.

        Args:
            directory: Path to the directory to scan.

        Returns:
            Sorted list of Markdown file paths.
        """
        directory = os.path.abspath(directory)
        md_files = []

        if self.recursive:
            for root, _dirs, files in os.walk(directory):
                for filename in files:
                    ext = os.path.splitext(filename)[1].lower()
                    if ext in self.extensions:
                        md_files.append(os.path.join(root, filename))
        else:
            for entry in os.listdir(directory):
                filepath = os.path.join(directory, entry)
                if os.path.isfile(filepath):
                    ext = os.path.splitext(entry)[1].lower()
                    if ext in self.extensions:
                        md_files.append(filepath)

        return sorted(md_files)

    def batch_analyze(
        self,
        filepaths: List[str],
        check_links: bool = True,
        show_progress: bool = True,
    ) -> BatchResult:
        """Analyze multiple Markdown files in parallel.

        Args:
            filepaths: List of file paths to analyze.
            check_links: Whether to check for broken links.
            show_progress: Whether to display a progress bar.

        Returns:
            BatchResult with analysis results for each file.
        """
        result = BatchResult(total_files=len(filepaths))
        start_time = time.time()

        if show_progress:
            try:
                from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeElapsedColumn

                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TaskProgressColumn(),
                    TimeElapsedColumn(),
                ) as progress:
                    task = progress.add_task("Analyzing files...", total=len(filepaths))
                    result = self._run_analyze(filepaths, check_links, progress, task)
            except ImportError:
                # Fall back to no progress bar
                result = self._run_analyze(filepaths, check_links)
        else:
            result = self._run_analyze(filepaths, check_links)

        result.total_time = time.time() - start_time
        return result

    def _run_analyze(
        self,
        filepaths: List[str],
        check_links: bool,
        progress=None,
        task=None,
    ) -> BatchResult:
        """Internal method to run analysis with optional progress tracking."""
        result = BatchResult(total_files=len(filepaths))
        analyzer = MarkdownAnalyzer()

        def process_file(filepath: str) -> Dict:
            try:
                analysis = analyzer.analyze_file(filepath)
                if not check_links:
                    analysis.broken_links = []
                return {
                    "filepath": filepath,
                    "status": "success",
                    "analysis": analysis,
                }
            except Exception as e:
                return {
                    "filepath": filepath,
                    "status": "error",
                    "error": str(e),
                }

        with ThreadPoolExecutor(max_workers=self.workers) as executor:
            future_to_file = {
                executor.submit(process_file, fp): fp for fp in filepaths
            }

            for future in as_completed(future_to_file):
                file_result = future.result()
                if file_result["status"] == "success":
                    result.processed_files += 1
                    result.results.append(file_result)
                else:
                    result.failed_files += 1
                    result.errors.append(file_result)

                if progress and task is not None:
                    progress.advance(task)

        return result

    def batch_convert(
        self,
        filepaths: List[str],
        to_format: str = "html",
        output_dir: Optional[str] = None,
        show_progress: bool = True,
    ) -> BatchResult:
        """Convert multiple Markdown files in parallel.

        Args:
            filepaths: List of file paths to convert.
            to_format: Target format ('html', 'text', 'json').
            output_dir: Directory for output files. Defaults to source directory.
            show_progress: Whether to display a progress bar.

        Returns:
            BatchResult with conversion results.
        """
        result = BatchResult(total_files=len(filepaths))
        start_time = time.time()
        converter = MarkdownConverter()

        ext_map = {
            "html": ".html",
            "text": ".txt",
            "json": ".json",
        }
        output_ext = ext_map.get(to_format, ".html")

        def process_file(filepath: str) -> Dict:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()

                converted = converter.convert(content, to_format)

                # Determine output path
                if output_dir:
                    os.makedirs(output_dir, exist_ok=True)
                    basename = os.path.splitext(os.path.basename(filepath))[0]
                    out_path = os.path.join(output_dir, basename + output_ext)
                else:
                    out_path = os.path.splitext(filepath)[0] + output_ext

                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(converted)

                return {
                    "filepath": filepath,
                    "output_path": out_path,
                    "status": "success",
                }
            except Exception as e:
                return {
                    "filepath": filepath,
                    "status": "error",
                    "error": str(e),
                }

        if show_progress:
            try:
                from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeElapsedColumn

                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TaskProgressColumn(),
                    TimeElapsedColumn(),
                ) as progress:
                    task = progress.add_task("Converting files...", total=len(filepaths))
                    with ThreadPoolExecutor(max_workers=self.workers) as executor:
                        future_to_file = {
                            executor.submit(process_file, fp): fp for fp in filepaths
                        }
                        for future in as_completed(future_to_file):
                            file_result = future.result()
                            if file_result["status"] == "success":
                                result.processed_files += 1
                                result.results.append(file_result)
                            else:
                                result.failed_files += 1
                                result.errors.append(file_result)
                            progress.advance(task)
            except ImportError:
                with ThreadPoolExecutor(max_workers=self.workers) as executor:
                    future_to_file = {
                        executor.submit(process_file, fp): fp for fp in filepaths
                    }
                    for future in as_completed(future_to_file):
                        file_result = future.result()
                        if file_result["status"] == "success":
                            result.processed_files += 1
                            result.results.append(file_result)
                        else:
                            result.failed_files += 1
                            result.errors.append(file_result)
        else:
            with ThreadPoolExecutor(max_workers=self.workers) as executor:
                future_to_file = {
                    executor.submit(process_file, fp): fp for fp in filepaths
                }
                for future in as_completed(future_to_file):
                    file_result = future.result()
                    if file_result["status"] == "success":
                        result.processed_files += 1
                        result.results.append(file_result)
                    else:
                        result.failed_files += 1
                        result.errors.append(file_result)

        result.total_time = time.time() - start_time
        return result

    def batch_check_links(
        self,
        filepaths: List[str],
        show_progress: bool = True,
    ) -> BatchResult:
        """Check links in multiple Markdown files.

        Args:
            filepaths: List of file paths to check.
            show_progress: Whether to display a progress bar.

        Returns:
            BatchResult with link checking results.
        """
        result = BatchResult(total_files=len(filepaths))
        start_time = time.time()
        analyzer = MarkdownAnalyzer()

        def process_file(filepath: str) -> Dict:
            try:
                analysis = analyzer.analyze_file(filepath)
                return {
                    "filepath": filepath,
                    "status": "success",
                    "broken_links": analysis.broken_links,
                    "total_links": analysis.link_count + analysis.image_count,
                }
            except Exception as e:
                return {
                    "filepath": filepath,
                    "status": "error",
                    "error": str(e),
                }

        with ThreadPoolExecutor(max_workers=self.workers) as executor:
            future_to_file = {
                executor.submit(process_file, fp): fp for fp in filepaths
            }
            for future in as_completed(future_to_file):
                file_result = future.result()
                if file_result["status"] == "success":
                    result.processed_files += 1
                    result.results.append(file_result)
                else:
                    result.failed_files += 1
                    result.errors.append(file_result)

        result.total_time = time.time() - start_time
        return result

    def generate_report(self, batch_result: BatchResult) -> str:
        """Generate a human-readable batch processing report.

        Args:
            batch_result: BatchResult from a batch operation.

        Returns:
            Formatted report string.
        """
        lines = [
            "=" * 60,
            "MarkPilot Batch Processing Report",
            "=" * 60,
            "",
            f"Total files:  {batch_result.total_files}",
            f"Processed:    {batch_result.processed_files}",
            f"Failed:       {batch_result.failed_files}",
            f"Success rate: {batch_result.success_rate:.1f}%",
            f"Total time:   {batch_result.total_time:.2f}s",
        ]

        if batch_result.total_time > 0 and batch_result.processed_files > 0:
            avg = batch_result.total_time / batch_result.processed_files
            lines.append(f"Avg per file: {avg:.3f}s")

        if batch_result.errors:
            lines.append("")
            lines.append(f"Errors ({len(batch_result.errors)}):")
            for err in batch_result.errors:
                lines.append(f"  - {err['filepath']}: {err.get('error', 'Unknown error')}")

        lines.append("")
        lines.append("=" * 60)

        return "\n".join(lines)
