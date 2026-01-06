# Blog Creator Workflow and Best Practices

This document defines the blog creation workflow, data structures, and best practices for all blog-creator agents.

## Workflow Overview

The blog creation process follows a **5-stage workflow**:

```
Stage 1: Style Extraction → Stage 2: Draft Generation → 
Stage 3: Review → Stage 4: Revision (iterative) → Stage 5: Illustration
```

**Stage 1: Style Extraction** (`@style-analyzer`)
- Analyzes 3-5 writing samples from author
- Extracts tone, voice, vocabulary, patterns
- Produces StyleProfile JSON

**Stage 2: Draft Generation** (`@content-drafter`)
- Reads author's rough idea notes
- Applies StyleProfile to generate initial draft
- Produces markdown blog post

**Stage 3: Review** (`@content-reviewer`)
- Checks draft against idea notes (source accuracy)
- Checks draft against StyleProfile (style consistency)
- Produces ReviewResult JSON with issues

**Stage 4: Revision** (`@content-drafter`)
- Incorporates review feedback and user requests
- Produces revised markdown draft
- Repeats Stage 3-4 until approved or max iterations

**Stage 5: Illustration** (`@illustrator`, optional)
- Analyzes final approved content
- Generates 2-3 contextual AI images
- Embeds images in markdown

## Data Structures

### StyleProfile

```json
{
  "tone": "string - overall tone (e.g., 'conversational with technical depth')",
  "voice": "string - person and voice type (e.g., 'first person, active voice')",
  "vocabulary_level": "string - complexity level (e.g., 'intermediate with domain terms')",
  "sentence_structure": "string - patterns (e.g., 'varied length, mix of simple and complex')",
  "paragraph_length": "string - typical length (e.g., 'medium (3-5 sentences)')",
  "common_phrases": ["string - recurring expressions"],
  "writing_patterns": ["string - opening/closing styles, transitions, emphasis"],
  "examples": ["string - representative sentences from author"]
}
```

### ReviewResult

```json
{
  "source_review": {
    "needs_revision": boolean,
    "issues": ["string - specific source accuracy problems"],
    "strengths": ["string - what's working well"]
  },
  "style_review": {
    "needs_revision": boolean,
    "issues": ["string - specific style consistency problems"],
    "strengths": ["string - what matches style profile"]
  }
}
```

### RevisionFeedback

```json
{
  "action": "approve | revise | skip",
  "source_issues": ["string - from ReviewResult"],
  "style_issues": ["string - from ReviewResult"],
  "user_requests": ["string - additional user feedback"]
}
```

## Best Practices

### Style Extraction

**Input Requirements:**
- Minimum 3 writing samples (prefer 5)
- Same genre and audience as target blog
- Representative of author's current voice
- Substantial length (500+ words each)

**Analysis Focus:**
- Patterns over individual quirks
- Concrete examples over abstractions
- What makes this voice unique
- Consistency across samples

**Output Quality:**
- Specific, actionable descriptions
- Example sentences demonstrating patterns
- Comprehensive coverage of all dimensions

### Draft Generation

**Source Fidelity:**
- Never invent facts not in idea notes
- Expand with context/explanation, not new claims
- Preserve author's core message and intent
- Flag where clarification needed

**Style Application:**
- Follow StyleProfile exactly (it's the spec)
- Use author's common phrases naturally
- Match sentence/paragraph patterns
- Don't over-polish or sanitize voice

**Content Structure:**
- Clear, logical flow
- Strong opening hook
- Well-organized body sections
- Satisfying conclusion

### Review Process

**Source Accuracy Checks:**
- Every claim traceable to idea notes
- No invented facts or sources
- Technical accuracy verified
- Key points from notes included

**Style Consistency Checks:**
- Tone matches profile throughout
- Voice consistent (person, active/passive)
- Vocabulary level appropriate
- Sentence structure patterns match
- Paragraph length within range
- Author's patterns present (openings, transitions, closings)
- Common phrases used naturally

**Review Quality:**
- Specific examples cited
- Clear explanation of issues
- Constructive suggestions provided
- Acknowledge what's working

### Revision Strategy

**Issue Prioritization:**
1. Source accuracy problems (facts first)
2. Major style deviations (tone, voice)
3. User-requested changes
4. Minor style refinements

**Revision Approach:**
- Address issues systematically
- Don't break what's working
- Maintain overall coherence
- Track changes across iterations

### Image Generation

**When to Illustrate:**
- Complex concepts needing visualization
- Key processes or workflows
- Abstract ideas benefiting from metaphors
- Data or statistics to visualize
- Opening hero image

**When NOT to Illustrate:**
- Over-saturating with images (max 3-4)
- Simple concepts not needing visuals
- Content that's self-explanatory
- Every single section (selective is better)

**Prompt Quality:**
- Specific subject and composition
- Clear style directive (minimalist, photographic, etc.)
- Mood and atmosphere specified
- Avoid requesting text in images

## Phase-Specific Guidance

### Phase 1: Manual Orchestration

**Current approach:**
- Agents use foundation tools (read_file, write_file, bash)
- LLM calls made via bash/API clients
- Manual coordination between stages
- File-based data exchange (JSON, markdown)

**Workflow:**
1. User provides writing samples and idea notes
2. User invokes `@style-analyzer` → produces style_profile.json
3. User invokes `@content-drafter` → produces draft_v1.md
4. User invokes `@content-reviewer` → produces review_result.json
5. User invokes `@content-drafter` with feedback → produces draft_v2.md
6. Repeat 4-5 until approved
7. User invokes `@illustrator` (optional) → produces illustrated_draft.md

### Phase 2: Tool Modules (Future)

**Planned tools:**
- `style-extraction`: MCP tool for style analysis
- `image-generation`: MCP tool for AI image creation
- `markdown-utils`: MCP tool for markdown processing

**Agent evolution:**
- Agents delegate to tools instead of manual LLM calls
- Cleaner separation of concerns
- Faster execution with specialized tools

### Phase 3: Recipe Automation (Future)

**Planned recipe:**
- Automated workflow orchestration
- Stage transitions handled automatically
- User approval gates at key points
- Resumable multi-turn workflow

## Error Handling

**Common Failures:**
- Insufficient writing samples → Request more
- Unclear idea notes → Ask for clarification
- Style profile missing → Run style extraction first
- API failures → Retry with exponential backoff
- Image generation timeout → Fallback provider or skip

**Recovery Strategies:**
- Save intermediate results (style profile, drafts)
- Support resumption from any stage
- Clear error messages with next steps
- Graceful degradation (e.g., skip images if failing)

## Quality Criteria

**Draft Approval Checklist:**
- ✅ All facts traceable to idea notes
- ✅ Tone matches style profile
- ✅ Voice consistent throughout
- ✅ Vocabulary level appropriate
- ✅ Sentence/paragraph patterns match
- ✅ Author's common phrases present
- ✅ Clear structure and flow
- ✅ Engaging and professional
- ✅ User satisfied with content

**When to Approve:**
- Review shows no critical issues (or all addressed)
- User feedback incorporated
- Style profile faithfully applied
- Content quality high
- User explicitly approves

**When to Continue Revising:**
- Source accuracy issues remain
- Style deviations not corrected
- User requests not addressed
- Quality concerns persist
- Under max iteration limit

## Success Metrics

**Good Output:**
- Sounds like the author wrote it themselves
- Content accurate to source material
- Professional polish without losing voice
- Reader engagement maintained
- Appropriate length and depth

**Warning Signs:**
- Generic AI writing voice
- Invented facts or sources
- Style inconsistencies
- Over-polished losing authenticity
- Missing key points from notes
