# style-extraction

**Extract and apply writing style from text samples for Amplifier applications**

A dual-purpose module that works both as a standalone library and as an Amplifier tool. Analyze writing samples to extract tone, voice, vocabulary patterns, and structural preferences, then use those profiles to guide content generation.

---

## Installation

```bash
cd modules/tool-style-extraction
pip install -e .
```

Or add to your bundle's dependencies:

```toml
dependencies = [
    "style-extraction @ file://${PROJECT_ROOT}/modules/tool-style-extraction"
]
```

---

## Quick Start

### As a Library

```python
from pathlib import Path
from style_extraction import StyleExtractor

# Initialize extractor
extractor = StyleExtractor()

# Extract style from writing samples
profile = await extractor.extract_style(Path("~/my_writings"))

# Use the profile
print(f"Writing tone: {profile.tone}")
print(f"Voice preference: {profile.voice}")
print(f"Common phrases: {', '.join(profile.common_phrases[:3])}")

# Convert to prompt text for LLM guidance
style_guidance = profile.to_prompt_text()
```

### As an Amplifier Tool

```python
from style_extraction import StyleExtractionTool

# Initialize tool
tool = StyleExtractionTool()

# Extract style
result = await tool.execute({
    "operation": "extract_style",
    "samples_dir": "~/my_writings"
})

if result.success:
    profile = result.output["profile"]
    prompt_text = result.output["prompt_text"]
    print(f"Extracted profile: {profile['tone']}")

# Validate samples before extraction
result = await tool.execute({
    "operation": "validate_samples",
    "samples_dir": "~/my_writings",
    "min_length": 500
})
```

---

## Features

- **Dual Interface**: Use as standalone library OR Amplifier tool
- **Comprehensive Style Analysis**: Extracts tone, vocabulary, sentence structure, voice, patterns
- **LLM-Powered Extraction**: Uses GPT-4o to analyze writing samples intelligently
- **Pydantic Models**: Type-safe profiles with validation
- **Graceful Fallbacks**: Handles extraction failures with default profiles
- **Sample Validation**: Check samples before extraction
- **Prompt-Ready Output**: Convert profiles to natural language for LLM prompts

---

## API Reference

### Library Interface

#### StyleExtractor

```python
class StyleExtractor:
    async def extract_style(self, samples_dir: Path) -> StyleProfile:
        """Extract style profile from writing samples.

        Args:
            samples_dir: Directory containing author's writing samples (*.md)

        Returns:
            StyleProfile containing extracted style characteristics

        Raises:
            StyleExtractionError: When extraction fails or no samples found
        """
```

#### StyleProfile

```python
class StyleProfile(BaseModel):
    tone: str                      # Overall tone (formal, conversational, technical)
    vocabulary_level: str          # Vocabulary complexity (simple, moderate, advanced)
    sentence_structure: str        # Typical sentence patterns
    paragraph_length: str          # Paragraph length preference
    voice: str                     # Active/passive voice preference
    common_phrases: list[str]      # Frequently used phrases
    writing_patterns: list[str]    # Common structural patterns
    examples: list[str]            # Example sentences capturing style

    def to_prompt_text(self) -> str:
        """Convert to natural language for LLM prompts."""
```

### Tool Interface

#### StyleExtractionTool

```python
class StyleExtractionTool:
    async def execute(self, input: dict[str, Any]) -> ToolResult:
        """Execute tool operation."""
```

**Operations:**

**extract_style**
```python
input = {
    "operation": "extract_style",
    "samples_dir": str,           # Path to directory with writing samples
    "min_samples": int | None,    # Minimum required samples (default 3)
    "max_samples": int | None     # Maximum samples to analyze (default 5)
}

# Returns:
{
    "success": True,
    "profile": {...},              # StyleProfile as dict
    "prompt_text": str,           # Natural language style guidance
    "message": str
}
```

**validate_samples**
```python
input = {
    "operation": "validate_samples",
    "samples_dir": str,
    "min_length": int | None      # Minimum chars per sample (default 500)
}

# Returns:
{
    "valid": True,
    "total_files": int,
    "valid_files": int,
    "small_files": int,
    "message": str
}
```

---

## Usage Examples

### Basic Library Usage

```python
from pathlib import Path
from style_extraction import StyleExtractor

extractor = StyleExtractor()

# Extract from your writing samples
profile = await extractor.extract_style(Path("~/blog_posts"))

# Examine the profile
print(f"Tone: {profile.tone}")
print(f"Vocabulary: {profile.vocabulary_level}")
print(f"Voice: {profile.voice}")
```

### Use in Content Generation

```python
# Extract author's style
profile = await extractor.extract_style(Path("~/writings"))

# Use in LLM prompt
prompt = f"""
Write a blog post about AI in software development.

Follow this writing style:
{profile.to_prompt_text()}
"""

# Generate content matching the style
result = await llm.complete(prompt)
```

### Tool Usage with Validation

```python
from style_extraction import StyleExtractionTool

tool = StyleExtractionTool()

# First, validate samples
validation = await tool.execute({
    "operation": "validate_samples",
    "samples_dir": "~/writings",
    "min_length": 500
})

if validation.success and validation.output["valid_files"] >= 3:
    # Samples are good, extract style
    result = await tool.execute({
        "operation": "extract_style",
        "samples_dir": "~/writings"
    })
    
    if result.success:
        profile_dict = result.output["profile"]
        style_guidance = result.output["prompt_text"]
```

### Serialize and Reuse

```python
# Extract once
profile = await extractor.extract_style(Path("~/writings"))

# Save for later use
with open("my_style.json", "w") as f:
    f.write(profile.model_dump_json(indent=2))

# Load and reuse
from style_extraction import StyleProfile

with open("my_style.json") as f:
    profile = StyleProfile.model_validate_json(f.read())
```

### Handle Extraction Failures

```python
from style_extraction import StyleExtractionError

try:
    profile = await extractor.extract_style(Path("~/empty_dir"))
except StyleExtractionError as e:
    print(f"Extraction failed: {e}")
    # Use default profile or prompt user for samples
```

---

## Configuration

### Writing Samples

The extractor works best with:
- **3-5 representative documents** (more is fine, but diminishing returns)
- **Markdown format** (*.md files)
- **Similar genre** (all blog posts, all technical writing, etc.)
- **Recent work** (reflects current style better than old writing)
- **Minimum 500 characters per sample** (for meaningful analysis)

### Sample Processing

- Processes up to 5 files by default (configurable via tool input)
- Limits to 3,000 characters per file (prevents context overflow)
- Combines samples for holistic analysis
- Uses GPT-4o for accurate extraction

---

## Entry Point Registration

The module registers itself as an Amplifier tool via entry point:

```toml
[project.entry-points."amplifier.tool"]
style-extraction = "style_extraction:StyleExtractionTool"
```

This allows Amplifier to discover and load the tool automatically.

---

## Error Handling

The module handles failures gracefully:

- **No samples found**: Raises `StyleExtractionError` (library) or returns error (tool)
- **LLM extraction fails**: Falls back to default profile with warning
- **Invalid directory**: Tool validates and returns clear error message
- **Partial extraction**: Returns profile with available fields, defaults for missing

```python
# Library: Exception handling
try:
    profile = await extractor.extract_style(Path("~/writings"))
except StyleExtractionError as e:
    print(f"Failed: {e}")

# Tool: Result checking
result = await tool.execute({...})
if not result.success:
    print(f"Error: {result.error['message']}")
```

---

## Development

### Setup

```bash
cd modules/tool-style-extraction
pip install -e ".[dev]"
```

### Run Tests

```bash
pytest
```

### Type Checking

```bash
pyright
```

---

## Architecture

### Modular Design

```
style_extraction/
├── models.py          # Data models (StyleProfile, StyleExtractionError)
├── extractor.py       # Core extraction logic (StyleExtractor)
├── tool.py            # Tool protocol wrapper (StyleExtractionTool)
└── __init__.py        # Public exports
```

### Separation of Concerns

- **models.py**: Data structures only, no business logic
- **extractor.py**: Core extraction algorithm, standalone functionality
- **tool.py**: Thin wrapper for Amplifier protocol, delegates to extractor
- **__init__.py**: Clean public API for both library and tool users

This architecture follows the "bricks and studs" philosophy:
- **Brick**: Self-contained `style_extraction` module
- **Studs**: Clean public interfaces (library API + tool protocol)
- **Regeneratable**: Can rebuild from spec without breaking contracts

---

## Integration Patterns

### In Amplifier Bundles

```yaml
# bundle.yaml
tools:
  - style-extraction  # Auto-discovered via entry point

behaviors:
  - name: blog-writer
    tools:
      - style-extraction
```

### As Library Dependency

```python
# In your module
from style_extraction import StyleExtractor, StyleProfile

# Use directly without tool protocol
extractor = StyleExtractor()
profile = await extractor.extract_style(samples_dir)
```

### Capability Registry Pattern (Optional)

```python
# Register with coordinator for shared state
extractor = StyleExtractor(coordinator=coordinator)
# Later, retrieve from capabilities
extractor = coordinator.get_capability("style_extraction.analyzer")
```

---

## License

MIT License - See project root LICENSE file.

---

## Learn More

- **Module Pattern**: Follows Amplifier dual-interface module pattern
- **Tool Protocol**: Implements `execute(input) -> ToolResult` contract
- **Pydantic Models**: Type-safe, validated data structures
- **PydanticAI**: Structured extraction with LLM
