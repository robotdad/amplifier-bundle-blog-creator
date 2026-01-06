# Quick Start Guide

Get up and running with the blog creator bundle in 5 minutes.

## 1. Prerequisites

```bash
# Install Amplifier
# See: https://github.com/microsoft/amplifier

# Set up API keys
export ANTHROPIC_API_KEY="your-anthropic-key"
export OPENAI_API_KEY="your-openai-key"      # Optional, for images
export GOOGLE_API_KEY="your-google-key"      # Optional, for images
```

## 2. Install Bundle

```bash
git clone https://github.com/robotdad/amplifier-bundle-blog-creator
cd amplifier-bundle-blog-creator

# Install tool modules
cd modules/tool-image-generation && uv sync && cd ../..
cd modules/tool-style-extraction && uv sync && cd ../..
```

## 3. Prepare Your Content

Create two things:

**Your writing samples** (3-5 existing blog posts):
```bash
mkdir ~/my_blog_samples
cp your-post-1.md ~/my_blog_samples/
cp your-post-2.md ~/my_blog_samples/
cp your-post-3.md ~/my_blog_samples/
```

**Your rough idea** (create idea_notes.md):
```markdown
# Idea: Why Event-Driven Architecture Matters

Random thoughts:
- Decoupling is key
- Async communication patterns
- Example from my work with payment processing
- Resilience and scalability benefits
```

## 4. Run the Recipe

```bash
amplifier recipe run blog-creator:recipes/create-blog-post.yaml \
  --input topic="$(cat idea_notes.md)" \
  --input style_samples_dir="~/my_blog_samples" \
  --input with_illustrations=true
```

## 5. Find Your Output

```bash
# Recipe creates:
cd ai_working/sessions/<session-id>/

# You'll find:
# - style_profile.json (extracted style)
# - draft_v1.md (initial draft)
# - review_result.json (review feedback)
# - draft_v2.md (revised draft)
# - illustrated_draft.md (with images, if enabled)
# - images/ (generated images)
```

## 6. What's Next?

### Iterate on Your Draft

```bash
# Review the draft
cat ai_working/sessions/<session-id>/draft_v2.md

# If you want changes, run revision manually:
amplifier --bundle blog-creator --agent content-drafter
# Provide feedback and get draft_v3.md
```

### Try Different Styles

```bash
# Use different writing samples
amplifier recipe run blog-creator:recipes/create-blog-post.yaml \
  --input topic="$(cat another_idea.md)" \
  --input style_samples_dir="~/technical_writing_samples" \
  --input additional_instructions="Keep under 1000 words, no jargon"
```

### Skip Illustrations

```bash
# Faster execution without images
amplifier recipe run blog-creator:recipes/create-blog-post.yaml \
  --input topic="..." \
  --input style_samples_dir="..." \
  --input with_illustrations=false
```

## Common Issues

**"StyleProfile not found"**
→ Make sure writing samples directory has .md files

**"API key not set"**
→ Export ANTHROPIC_API_KEY environment variable

**"Image generation failed"**
→ Set OPENAI_API_KEY or GOOGLE_API_KEY for images

**"Recipe session already exists"**
→ Use `amplifier recipe resume <session-id>` to continue

## Success!

You now have a polished blog post matching your writing style! 🎉

For more details, see README.md
