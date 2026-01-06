"""Amplifier Tool protocol wrapper for StyleExtractor.

This module provides a thin wrapper that exposes the StyleExtractor library
through the Amplifier Tool protocol, enabling orchestration use while preserving
the ability to use StyleExtractor directly as a library.
"""

import logging
from pathlib import Path
from typing import Any

from amplifier_core import ToolResult

from .extractor import StyleExtractor
from .models import StyleExtractionError

logger = logging.getLogger(__name__)


class StyleExtractionTool:
    """Tool protocol wrapper for style extraction.
    
    Wraps the StyleExtractor library to expose it through the Amplifier Tool protocol.
    This enables both standalone library usage and orchestrated tool usage.
    
    Operations:
        - extract_style: Extract style profile from writing samples
        - validate_samples: Validate that samples directory is suitable
    
    Example (as tool):
        >>> tool = StyleExtractionTool()
        >>> result = await tool.execute({
        ...     "operation": "extract_style",
        ...     "samples_dir": "~/writings"
        ... })
        
    Example (library usage):
        >>> from style_extraction import StyleExtractor
        >>> extractor = StyleExtractor()
        >>> profile = await extractor.extract_style(Path("~/writings"))
    """
    
    def __init__(self):
        """Initialize the tool wrapper."""
        self._extractor = StyleExtractor()
    
    @property
    def name(self) -> str:
        """Tool name for invocation."""
        return "style-extraction"
    
    @property
    def description(self) -> str:
        """Human-readable tool description."""
        return (
            "Extract writing style profile from text samples. Analyzes tone, vocabulary, "
            "sentence structure, voice, and patterns to create a profile that can guide "
            "content generation to match the author's style."
        )
    
    async def execute(self, input: dict[str, Any]) -> ToolResult:
        """Execute tool operation.
        
        Args:
            input: Operation parameters with required 'operation' field
                
        Operations:
            extract_style:
                - samples_dir (str): Path to directory with writing samples
                - min_samples (int, optional): Minimum required samples (default 3)
                - max_samples (int, optional): Maximum samples to analyze (default 5)
                
            validate_samples:
                - samples_dir (str): Path to directory with writing samples
                - min_length (int, optional): Minimum chars per sample (default 500)
        
        Returns:
            ToolResult with operation outcome
        """
        operation = input.get("operation")
        
        if not operation:
            return ToolResult(
                success=False,
                error={
                    "message": "Missing 'operation' field in input",
                    "valid_operations": ["extract_style", "validate_samples"]
                }
            )
        
        try:
            if operation == "extract_style":
                return await self._execute_extract_style(input)
            elif operation == "validate_samples":
                return await self._execute_validate_samples(input)
            else:
                return ToolResult(
                    success=False,
                    error={
                        "message": f"Unknown operation: {operation}",
                        "valid_operations": ["extract_style", "validate_samples"]
                    }
                )
        except Exception as e:
            logger.exception(f"Tool execution failed for operation '{operation}'")
            return ToolResult(
                success=False,
                error={
                    "message": str(e),
                    "operation": operation,
                    "type": type(e).__name__
                }
            )
    
    async def _execute_extract_style(self, input: dict[str, Any]) -> ToolResult:
        """Execute style extraction operation.
        
        Args:
            input: Extraction parameters
            
        Returns:
            ToolResult with extraction outcome
        """
        # Validate required fields
        samples_dir_str = input.get("samples_dir")
        
        if not samples_dir_str:
            return ToolResult(
                success=False,
                error={"message": "Missing required field: 'samples_dir'"}
            )
        
        # Parse path
        samples_dir = Path(samples_dir_str).expanduser()
        
        # Optional parameters (not currently used but kept for future enhancement)
        min_samples = input.get("min_samples", 3)
        max_samples = input.get("max_samples", 5)
        
        try:
            # Extract the style
            profile = await self._extractor.extract_style(samples_dir)
            
            # Convert StyleProfile to ToolResult
            return ToolResult(
                success=True,
                output={
                    "success": True,
                    "profile": profile.model_dump(),
                    "prompt_text": profile.to_prompt_text(),
                    "message": f"Successfully extracted style profile from {samples_dir}"
                }
            )
        except StyleExtractionError as e:
            return ToolResult(
                success=False,
                error={
                    "message": str(e),
                    "samples_dir": str(samples_dir),
                    "type": "StyleExtractionError"
                }
            )
    
    async def _execute_validate_samples(self, input: dict[str, Any]) -> ToolResult:
        """Validate that samples directory is suitable for extraction.
        
        Args:
            input: Contains 'samples_dir' and optional 'min_length'
            
        Returns:
            ToolResult with validation status
        """
        samples_dir_str = input.get("samples_dir")
        
        if not samples_dir_str:
            return ToolResult(
                success=False,
                error={"message": "Missing required field: 'samples_dir'"}
            )
        
        # Parse parameters
        samples_dir = Path(samples_dir_str).expanduser()
        min_length = input.get("min_length", 500)
        
        # Check if directory exists
        if not samples_dir.exists():
            return ToolResult(
                success=False,
                error={
                    "message": f"Directory does not exist: {samples_dir}",
                    "samples_dir": str(samples_dir)
                }
            )
        
        if not samples_dir.is_dir():
            return ToolResult(
                success=False,
                error={
                    "message": f"Path is not a directory: {samples_dir}",
                    "samples_dir": str(samples_dir)
                }
            )
        
        # Find markdown files
        files = list(samples_dir.glob("**/*.md"))
        
        if not files:
            return ToolResult(
                success=False,
                error={
                    "message": f"No markdown files found in {samples_dir}",
                    "samples_dir": str(samples_dir)
                }
            )
        
        # Check file sizes
        valid_files = []
        small_files = []
        
        for file in files:
            try:
                content = file.read_text(encoding="utf-8")
                if len(content) >= min_length:
                    valid_files.append(str(file))
                else:
                    small_files.append(str(file))
            except Exception as e:
                logger.warning(f"Could not read {file}: {e}")
        
        # Return validation result
        if valid_files:
            return ToolResult(
                success=True,
                output={
                    "valid": True,
                    "total_files": len(files),
                    "valid_files": len(valid_files),
                    "small_files": len(small_files),
                    "min_length": min_length,
                    "samples_dir": str(samples_dir),
                    "message": f"Found {len(valid_files)} suitable samples in {samples_dir}"
                }
            )
        else:
            return ToolResult(
                success=False,
                error={
                    "message": f"No suitable samples found (all files < {min_length} chars)",
                    "total_files": len(files),
                    "min_length": min_length,
                    "samples_dir": str(samples_dir)
                }
            )
