# markdown-utils

Pure Python markdown processing utilities for blog creation.

## About

This is a **library-only** module (not a tool module). It provides simple, synchronous markdown utilities that are best used via direct Python imports.

## Features

- Title extraction from markdown content
- Slug generation from text
- Markdown structure parsing
- Image insertion helpers

## Usage

```python
from amplifier_module_markdown_utils import (
    extract_title,
    extract_title_from_file,
    slugify
)

# Extract title
title = extract_title(markdown_content)

# Generate URL-friendly slug
slug = slugify("My Blog Post Title")  # "my-blog-post-title"

# Extract from file
title = extract_title_from_file(Path("post.md"))
```

## Why Not a Tool Module?

This module contains simple, synchronous utilities that:
- Execute in microseconds (no I/O overhead)
- Are trivial to use directly in Python
- Don't benefit from orchestration layer
- Have no complex state or provider fallbacks

Wrapping these as Amplifier tools would add unnecessary complexity without benefit.

## Installation

```bash
# Copy into your bundle's modules/ directory
# No external dependencies required
```

## Dependencies

None - pure Python standard library only.
