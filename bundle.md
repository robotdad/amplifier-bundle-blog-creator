---
bundle:
  name: blog-creator
  version: 0.1.0
  description: AI-powered blog creation with style-aware generation and iterative refinement

includes:
  - bundle: git+https://github.com/microsoft/amplifier-foundation@main
  - bundle: blog-creator:behaviors/blog-creator

providers:
  - module: provider-anthropic
    source: git+https://github.com/microsoft/amplifier-module-provider-anthropic@main

agents:
  include:
    - blog-creator:blog-creator-expert
    - blog-creator:style-analyzer
    - blog-creator:content-drafter
    - blog-creator:content-reviewer
    - blog-creator:illustrator

metadata:
  author: "robotdad"
  license: MIT
  repository: "https://github.com/robotdad/amplifier-bundle-blog-creator"
  tags:
    - content-creation
    - writing
    - ai-generation
    - style-analysis
---

# Blog Creator Bundle

Transform ideas into polished, illustrated blog posts matching your unique voice.

## Features

- **Style-aware generation**: Analyzes your writing samples to match your voice
- **Iterative refinement**: Review and revise until perfect
- **Multi-stage workflow**: Style → Draft → Review → Revision → Illustration
- **Specialized agents**: Expert agents for each stage

## Quick Start

```bash
# Start with foundation capabilities
amplifier --bundle blog-creator

# Use specialized agents
@style-analyzer - Extract writing style from samples
@content-drafter - Generate initial draft
@content-reviewer - Review for accuracy and consistency  
@illustrator - Generate contextual images
```

## Workflow

1. **Style Extraction**: Analyze writing samples with `@style-analyzer`
2. **Draft Generation**: Create initial draft with `@content-drafter`
3. **Review**: Check accuracy and style with `@content-reviewer`
4. **Revision**: Refine draft with `@content-drafter` (iterative)
5. **Illustration**: Add images with `@illustrator` (optional)

## Phase 1 Status

- ✅ Bundle infrastructure and agents
- ⏳ Tool modules (Phase 2)
- ⏳ Recipe automation (Phase 3)

Current approach: Use foundation tools (read_file, write_file, bash) for LLM calls. Tool modules coming in Phase 2.

---

@blog-creator:context/blog-creator-instructions.md

---

@foundation:context/shared/common-system-base.md
