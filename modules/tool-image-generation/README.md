# image-generation

**Multi-provider AI image generation tool for Amplifier**

Generate images using DALL-E, Imagen, or GPT-Image-1 through a unified interface with automatic fallback, cost tracking, and parallel generation support.

This module provides both a **standalone library interface** and an **Amplifier Tool protocol interface**, making it usable in two ways:
- **As a library**: Direct Python import for use in any application
- **As an Amplifier tool**: Automated discovery and integration via tool protocol

---

## Installation

```bash
cd amplifier-bundle-blog-creator/modules/tool-image-generation
uv sync
```

Or install in your environment:

```bash
uv pip install -e amplifier-bundle-blog-creator/modules/tool-image-generation
```

---

## Usage

### As a Library (Direct Import)

Use the `ImageGenerator` class directly in your Python code:

```python
from pathlib import Path
from image_generation import ImageGenerator

# Initialize generator
generator = ImageGenerator()

# Generate image
result = await generator.generate(
    prompt="A serene mountain landscape at sunset",
    output_path=Path("output/mountain.png")
)

if result.success:
    print(f"Generated with {result.api_used} for ${result.cost:.2f}")
    print(f"Saved to: {result.local_path}")
```

### As an Amplifier Tool

The tool is automatically discovered via entry points when installed:

```python
from image_generation import ImageGenerationTool

# Create tool instance
tool = ImageGenerationTool()

# Use via Tool protocol
result = await tool.execute({
    "operation": "generate",
    "prompt": "A serene mountain landscape at sunset",
    "output_path": "output/mountain.png"
})

print(result.output)  # ToolResult output
```

### Tool Operations

The tool protocol exposes three operations:

#### 1. Generate Image

```python
result = await tool.execute({
    "operation": "generate",
    "prompt": "A minimalist technical diagram",
    "output_path": "diagrams/architecture.png",
    "preferred_api": "imagen",  # Optional: "imagen", "dalle", "gptimage", "openai", "google"
    "params": {                  # Optional: provider-specific parameters
        "quality": "hd",
        "size": "1024x1024"
    }
})
```

#### 2. Check Availability

```python
result = await tool.execute({
    "operation": "check_availability",
    "provider": "imagen"  # "imagen", "dalle", "gptimage", "openai", "google"
})
```

#### 3. Get Cost Estimate

```python
result = await tool.execute({
    "operation": "get_cost_estimate",
    "provider": "dalle",
    "params": {"quality": "hd"}
})
```

---

## Features

- **Multi-Provider Support**: DALL-E 3, Imagen 4, GPT-Image-1
- **Automatic Fallback**: Tries other providers if preferred fails
- **Cost Tracking**: Estimates and tracks generation costs
- **Dual Interface**: Use as library or Amplifier tool
- **Type Safety**: Full type hints and Pydantic models
- **Entry Point Discovery**: Automatic registration via `amplifier.tool` entry point

---

## API Reference

### ImageGenerator (Library Interface)

Primary interface for direct library usage.

```python
class ImageGenerator:
    async def generate(
        self,
        prompt: str,
        output_path: Path,
        *,
        preferred_api: str | None = None,
        params: dict | None = None,
    ) -> ImageResult:
        """Generate image using best available provider.

        Args:
            prompt: Text description of image to generate
            output_path: Where to save the generated image
            preferred_api: Optional API preference (imagen, dalle, gptimage)
            params: Optional provider-specific parameters

        Returns:
            ImageResult with status, cost, and path information
        """
```

### ImageGenerationTool (Tool Protocol)

Amplifier Tool protocol wrapper.

```python
class ImageGenerationTool:
    @property
    def name(self) -> str:
        """Tool name for invocation."""
        return "image-generation"
    
    @property
    def description(self) -> str:
        """Human-readable tool description."""
        
    async def execute(self, input: dict[str, Any]) -> ToolResult:
        """Execute tool operation.
        
        Args:
            input: Operation parameters with required 'operation' field
            
        Returns:
            ToolResult with operation outcome
        """
```

### ImageResult

Result of image generation operation.

```python
@dataclass
class ImageResult:
    success: bool          # Whether generation succeeded
    api_used: str          # Which provider was used (imagen, dalle, gptimage)
    cost: float            # Estimated cost in USD
    local_path: Path       # Where image was saved
    error: str | None      # Error message if failed
```

---

## Configuration

### API Keys

Set environment variables for the providers you want to use:

```bash
# OpenAI (for DALL-E 3 and GPT-Image-1)
export OPENAI_API_KEY=your_openai_key

# Google (for Imagen 4)
export GOOGLE_API_KEY=your_google_key
```

The module automatically detects which APIs are configured and uses them.

### Default Behavior

- **Preferred API**: GPT-Image-1 (best quality/cost ratio)
- **Fallback Order**: gptimage → imagen → dalle
- **Quality**: Standard (medium for GPT-Image-1)
- **Size**: 1024x1024

---

## Supported Providers

### GPT-Image-1 (OpenAI)

- **Model**: gpt-image-1
- **Cost**: $0.02-$0.08 per image (quality-dependent)
- **Quality**: low, medium, high, auto
- **Sizes**: 1024x1024, 1024x1792, 1792x1024
- **Format**: Base64-encoded PNG

### DALL-E 3 (OpenAI)

- **Model**: dall-e-3
- **Cost**: $0.04-$0.08 per image (quality-dependent)
- **Quality**: standard, hd
- **Sizes**: 1024x1024, 1024x1792, 1792x1024
- **Format**: URL download

### Imagen 4 (Google)

- **Model**: imagen-4.0-generate-001
- **Cost**: ~$0.03-$0.04 per image
- **Aspect Ratios**: 1:1, 16:9, 9:16, 4:3, 3:4
- **Format**: Binary bytes

---

## Entry Point Integration

The tool is automatically discoverable via the `amplifier.tool` entry point:

```toml
[project.entry-points."amplifier.tool"]
image-generation = "image_generation:ImageGenerationTool"
```

This enables Amplifier to automatically:
1. Discover the tool at runtime
2. Load and instantiate it
3. Make it available to agents

No manual registration required!

---

## Development

### Setup

```bash
cd amplifier-bundle-blog-creator/modules/tool-image-generation
uv sync --dev
```

### Run Tests

```bash
uv run pytest
```

### Type Checking

```bash
uv run pyright
```

---

## Differences from Original Module

This tool module is derived from `amplifier-module-image-generation` with these changes:

1. **Tool Protocol Wrapper**: Added `ImageGenerationTool` class that wraps `ImageGenerator`
2. **Entry Point**: Added `amplifier.tool` entry point for automatic discovery
3. **Dual Export**: `__init__.py` exports both library and tool interfaces
4. **Tool Operations**: Structured operations for `generate`, `check_availability`, `get_cost_estimate`
5. **ToolResult Format**: Returns Amplifier `ToolResult` instead of custom models

The core `ImageGenerator` library remains unchanged and fully compatible.

---

## Migration from Original Module

If you're using the original `amplifier-module-image-generation`:

**Before (Library Only):**
```python
from amplifier_module_image_generation import ImageGenerator
generator = ImageGenerator()
result = await generator.generate(prompt, output_path)
```

**After (Same Library Interface):**
```python
from image_generation import ImageGenerator
generator = ImageGenerator()
result = await generator.generate(prompt, output_path)
```

**New (Tool Interface):**
```python
from image_generation import ImageGenerationTool
tool = ImageGenerationTool()
result = await tool.execute({
    "operation": "generate",
    "prompt": prompt,
    "output_path": str(output_path)
})
```

---

## License

MIT License - See LICENSE file.

---

## Learn More

- [Amplifier Tool Protocol](https://github.com/microsoft/amplifier/docs/TOOL_CONTRACT.md)
- [Original Image Generation Module](../../amplifier-module-image-generation/)
- [Amplifier Documentation](https://github.com/microsoft/amplifier)
