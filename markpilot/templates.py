"""
Template system for MarkPilot-CLI.

Provides built-in templates for common Markdown documents and
supports custom YAML-based templates with variable substitution.
"""

import os
import re
from datetime import date
from typing import Dict, Optional


# Built-in template registry
BUILTIN_TEMPLATES = {
    "readme-standard": {
        "name": "Standard README",
        "description": "A clean, standard README template",
        "content": """\
# {title}

{description}

## Installation

```bash
pip install {package_name}
```

## Quick Start

```python
import {package_name}

# Your code here
```

## Features

- Feature 1
- Feature 2
- Feature 3

## Usage

Detailed usage instructions here.

## API Reference

### `function_name(param1, param2)`

Description of the function.

**Parameters:**
- `param1` (str): Description of param1.
- `param2` (int): Description of param2.

**Returns:**
- `result` (bool): Description of return value.

## Configuration

Configuration options and environment variables.

## Contributing

Contributions are welcome! Please read the [Contributing Guide](CONTRIBUTING.md) first.

## License

This project is licensed under the {license} License - see the [LICENSE](LICENSE) file for details.
""",
    },
    "readme-minimal": {
        "name": "Minimal README",
        "description": "A minimal, concise README template",
        "content": """\
# {title}

{description}

## Install

```bash
pip install {package_name}
```

## Usage

```python
import {package_name}
```

## License

{license}
""",
    },
    "readme-detailed": {
        "name": "Detailed README",
        "description": "A comprehensive README with all sections",
        "content": """\
# {title}

> {description}

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-{license}-green.svg)](LICENSE)

## Table of Contents

- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Configuration](#configuration)
- [API Reference](#api-reference)
- [Examples](#examples)
- [Contributing](#contributing)
- [Changelog](#changelog)
- [License](#license)

## Features

- Feature 1: Description
- Feature 2: Description
- Feature 3: Description

## Installation

### Requirements

- Python 3.8+
- Dependencies listed in requirements.txt

### From PyPI

```bash
pip install {package_name}
```

### From Source

```bash
git clone https://github.com/{author}/{package_name}.git
cd {package_name}
pip install -e .
```

## Quick Start

```python
from {package_name} import main

result = main()
print(result)
```

## Usage

### Basic Usage

```python
# Basic example
```

### Advanced Usage

```python
# Advanced example
```

## Configuration

Create a config file:

```yaml
key: value
```

## API Reference

### Module `{package_name}`

#### Functions

##### `main()`

Main entry point.

## Examples

See the `examples/` directory for more examples.

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for details.

## License

This project is licensed under the {license} License.
""",
    },
    "changelog": {
        "name": "CHANGELOG",
        "description": "Standard CHANGELOG template following Keep a Changelog format",
        "content": """\
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [{version}] - {date}

### Added
- Initial release

### Changed
- Nothing yet

### Deprecated
- Nothing yet

### Removed
- Nothing yet

### Fixed
- Nothing yet

### Security
- Nothing yet
""",
    },
    "contributing": {
        "name": "CONTRIBUTING",
        "description": "Standard contributing guidelines template",
        "content": """\
# Contributing to {title}

First off, thank you for considering contributing to {title}! It's people like you that make {title} such a great tool.

## Code of Conduct

This project and everyone participating in it is governed by a Code of Conduct. By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

1. Use the GitHub Issues tracker
2. Include a clear description of the bug
3. Include steps to reproduce the bug
4. Include expected vs actual behavior

### Suggesting Enhancements

1. Use the GitHub Issues tracker
2. Describe the enhancement you'd like
3. Explain why this enhancement would be useful

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Add tests for your changes
5. Ensure all tests pass: `python -m pytest`
6. Commit your changes: `git commit -m 'Add some feature'`
7. Push to the branch: `git push origin feature/my-feature`
8. Submit a pull request

## Development Setup

```bash
git clone https://github.com/{author}/{package_name}.git
cd {package_name}
pip install -e ".[dev]"
python -m pytest
```

## Coding Standards

- Follow PEP 8 style guidelines
- Write docstrings for all public functions and classes
- Maintain test coverage above 80%
- Type hints are encouraged

## Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
feat: add new feature
fix: resolve a bug
docs: update documentation
style: format code
refactor: restructure code
test: add tests
chore: update tooling
```

## License

By contributing, you agree that your contributions will be licensed under the {license} License.
""",
    },
}


class TemplateEngine:
    """Manages and renders Markdown templates."""

    VARIABLE_RE = re.compile(r"\{(\w+)\}")

    def __init__(self, custom_template_dir: Optional[str] = None):
        """Initialize the template engine.

        Args:
            custom_template_dir: Path to a directory containing custom YAML templates.
        """
        self.custom_template_dir = custom_template_dir
        self._custom_templates: Dict[str, dict] = {}

        if custom_template_dir and os.path.isdir(custom_template_dir):
            self._load_custom_templates(custom_template_dir)

    def list_templates(self) -> Dict[str, dict]:
        """List all available templates (built-in + custom).

        Returns:
            Dictionary mapping template names to their metadata.
        """
        templates = {}
        for name, tmpl in BUILTIN_TEMPLATES.items():
            templates[name] = {
                "name": tmpl["name"],
                "description": tmpl["description"],
                "source": "built-in",
            }
        for name, tmpl in self._custom_templates.items():
            templates[name] = {
                "name": tmpl.get("name", name),
                "description": tmpl.get("description", ""),
                "source": "custom",
            }
        return templates

    def get_template(self, name: str) -> str:
        """Get a template's raw content by name.

        Args:
            name: Template name (built-in or custom).

        Returns:
            Raw template content string.

        Raises:
            ValueError: If the template is not found.
        """
        if name in BUILTIN_TEMPLATES:
            return BUILTIN_TEMPLATES[name]["content"]
        if name in self._custom_templates:
            return self._custom_templates[name]["content"]
        available = list(BUILTIN_TEMPLATES.keys()) + list(self._custom_templates.keys())
        raise ValueError(
            f"Template '{name}' not found. Available templates: {available}"
        )

    def render(
        self,
        name: str,
        variables: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> str:
        """Render a template with variable substitution.

        Variables are specified as {variable_name} in templates and
        replaced with the provided values.

        Default variables:
        - title: Project title
        - description: Project description
        - author: Author name
        - package_name: Python package name
        - license: License type
        - version: Version string
        - date: Current date (YYYY-MM-DD)
        - year: Current year

        Args:
            name: Template name.
            variables: Dictionary of variable name to value.
            **kwargs: Additional variables as keyword arguments.

        Returns:
            Rendered template content.

        Raises:
            ValueError: If the template is not found.
        """
        template = self.get_template(name)

        # Build variable context with defaults
        context: Dict[str, str] = {
            "title": "My Project",
            "description": "A brief description of the project.",
            "author": "Your Name",
            "package_name": "my_project",
            "license": "MIT",
            "version": "0.1.0",
            "date": date.today().isoformat(),
            "year": str(date.today().year),
        }

        # Merge user-provided variables
        if variables:
            context.update(variables)
        context.update(kwargs)

        # Substitute variables
        def replace_var(match):
            var_name = match.group(1)
            return context.get(var_name, match.group(0))

        return self.VARIABLE_RE.sub(replace_var, template)

    def render_from_file(
        self,
        template_path: str,
        variables: Optional[Dict[str, str]] = None,
        **kwargs,
    ) -> str:
        """Render a template from a custom file.

        Args:
            template_path: Path to the template file.
            variables: Dictionary of variable name to value.
            **kwargs: Additional variables as keyword arguments.

        Returns:
            Rendered template content.
        """
        with open(template_path, "r", encoding="utf-8") as f:
            template = f.read()

        context: Dict[str, str] = {
            "title": "My Project",
            "description": "A brief description of the project.",
            "author": "Your Name",
            "package_name": "my_project",
            "license": "MIT",
            "version": "0.1.0",
            "date": date.today().isoformat(),
            "year": str(date.today().year),
        }

        if variables:
            context.update(variables)
        context.update(kwargs)

        def replace_var(match):
            var_name = match.group(1)
            return context.get(var_name, match.group(0))

        return self.VARIABLE_RE.sub(replace_var, template)

    def _load_custom_templates(self, directory: str) -> None:
        """Load custom templates from a directory.

        Expects YAML files with 'name', 'description', and 'content' fields.

        Args:
            directory: Path to the templates directory.
        """
        try:
            import yaml
        except ImportError:
            return

        for filename in os.listdir(directory):
            if filename.endswith((".yaml", ".yml")):
                filepath = os.path.join(directory, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = yaml.safe_load(f)
                    if data and "content" in data:
                        name = data.get("name", os.path.splitext(filename)[0])
                        # Use filename (without extension) as the key
                        key = os.path.splitext(filename)[0]
                        self._custom_templates[key] = data
                except Exception:
                    continue
