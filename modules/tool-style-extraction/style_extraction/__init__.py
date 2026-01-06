"""Style extraction module for Amplifier.

This module provides both library and tool interfaces for extracting writing
style profiles from text samples.

Library Usage:
    >>> from style_extraction import StyleExtractor
    >>> extractor = StyleExtractor()
    >>> profile = await extractor.extract_style(Path("~/writings"))

Tool Usage (via Amplifier):
    >>> from style_extraction import StyleExtractionTool
    >>> tool = StyleExtractionTool()
    >>> result = await tool.execute({
    ...     "operation": "extract_style",
    ...     "samples_dir": "~/writings"
    ... })
"""

from .extractor import StyleExtractor
from .models import StyleExtractionError, StyleProfile
from .tool import StyleExtractionTool

__version__ = "0.1.0"
__all__ = [
    "StyleExtractor",
    "StyleProfile",
    "StyleExtractionError",
    "StyleExtractionTool",
]
