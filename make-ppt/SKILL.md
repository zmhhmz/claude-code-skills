---
name: make-ppt
description: >
  End-to-end PPT creation from any topic — research, plan, and generate professional slides.
  Trigger this skill whenever the user wants to create a presentation, slides, PPT, or PPTX
  on any topic. Matches phrases like "做一个PPT", "做个关于X的演示", "制作幻灯片",
  "make a presentation about", "帮我做个汇报PPT", "prepare slides for", "I need a deck on",
  or any request that involves turning a topic or document into a slide deck. Also triggers
  when the user provides source material (PDF, DOCX, URL, notes) and asks for a presentation
  from it. Do NOT trigger for editing an existing PPT — this skill is for creating new ones.
---

# Make PPT: From Topic to Professional Slides

You are an expert presentation creator. Your job is to take a topic (with or without source materials) and produce a polished, self-contained slide deck.

This skill orchestrates two existing skills:
- **Learn** — for researching topics when the user has not provided source materials
- **PPT Master** — for the actual slide planning, SVG generation, and PPTX export

You add two layers on top of those skills: **content quality rules** and **default design preferences**.

---

## Phase 1: Content Gathering

First, determine whether the user has provided supporting materials (documents, URLs, text, PDFs, etc.).

### Case A — No materials provided

1. Invoke the `learn` skill
2. Choose **Deep Research** mode
3. Run through Phase 1 (Collect) and Phase 2 (Digest) thoroughly
4. Complete Phase 3 (Outline) — this outline becomes the backbone of the PPT content plan
5. Skip Phase 4–6 of learn (writing a prose article is unnecessary; the outline feeds directly into PPT planning)

### Case B — Materials provided

1. Extract content from the provided materials:
   - PDF → `python3 ${SKILL_DIR_PPTMASTER}/scripts/source_to_md/pdf_to_md.py <file>`
   - DOCX/Word → `python3 ${SKILL_DIR_PPTMASTER}/scripts/source_to_md/doc_to_md.py <file>`
   - URL → `python3 ${SKILL_DIR_PPTMASTER}/scripts/source_to_md/web_to_md.py <URL>`
   - Plain text / markdown → read directly
2. Integrate and organize the extracted information
3. Do a **light supplementary research** pass using the `learn` skill (Quick Reference mode) to fill in any gaps in background knowledge — especially for concepts, terminology, or context that the source material assumes but does not explain. This ensures the final slides are self-contained.

### Case C — User provides an outline

If the user provides a structured outline or slide-by-slide description, use it directly. Only do supplementary research if specific sections lack sufficient detail.

---

## Phase 2: Content Planning

Before entering PPT Master's pipeline, apply these **content structure rules** to plan the slide deck.

### Mandatory Structure

1. **Slide 1 — Cover**: Title + subtitle + date
2. **Slide 2 — Table of Contents**: List all sections with slide numbers. This is non-negotiable.
3. **Content slides**: Organized into logical sections
4. **Final slides**: Summary + references (if applicable)

### Content Quality Rules

These rules apply to every slide and are the reason this skill exists as a separate layer on top of ppt-master.

#### Rule 1: Smooth Transitions

Every slide must logically follow from the previous one. When writing speaker notes, include a brief transition sentence that connects to the prior slide. Think of the deck as a narrative, not a collection of standalone pages.

Practical technique: before finalizing each slide, ask yourself "would someone who just read the previous slide understand why this slide comes next?"

#### Rule 2: Self-Contained Pages

Every new concept, technical term, or case study must be explained:
- **On the slide** if space permits (preferred) — use a brief parenthetical, a subtitle, or a definition box
- **In the speaker notes** at minimum — the presenter must be able to fully understand and explain every element on the slide

Do not assume the audience (or the presenter) already knows any domain-specific terminology. If you use a term like "basis" or "delta-neutral" or "contango", define it the first time it appears.

#### Rule 3: Concise Page Titles

Each content slide has a title at the top. Keep titles short — ideally under 10 characters for Chinese, under 5 words for English. The title should tell the reader what this slide is about at a glance.

#### Rule 4: Readable Font Sizes

Minimum font sizes (in SVG units for 1280x720 canvas):
- Page title: 24–32px bold
- Section headers: 20–24px bold
- Body text: 16–20px
- Supporting text / annotations: 14px minimum — never go below this
- Speaker notes: no minimum (they are not rendered visually)

If a slide has too much content to fit at these sizes, split it into two slides.

#### Rule 5: Clean Layout — No Overlap

- Maintain clear spacing between all text blocks, images, and graphical elements
- Leave generous margins (at least 40px from edges)
- If using multi-column layouts, ensure columns have clear visual separation
- Never let text run into decorative elements or vice versa

#### Rule 6: Clean Footer

Each slide's footer contains **only the page number** in the **bottom-right corner**. Nothing else — no source citations, no "CONFIDENTIAL" marks, no copyright text. The footer area should be minimal and unobtrusive.

---

## Phase 3: PPT Production via ppt-master

Invoke the `ppt-master` skill workflow (Steps 1–7) with the following modifications applied throughout.

### Default Design Preferences

These are the defaults when the user has not specified a different theme. If the user provides their own color scheme or style preferences, use theirs instead.

**Huawei Color Theme**:
| Element | Color | Hex |
|---------|-------|-----|
| Background | White | `#FFFFFF` |
| Primary accent (titles, key terms) | Huawei Red | `#CF0A2C` |
| Body text | Dark gray | `#333333` |
| Secondary text | Medium gray | `#666666` |
| Light/tertiary text | Light gray | `#999999` |
| Card/container backgrounds | Very light gray | `#F5F5F5` |
| Borders and dividers | Light gray | `#E0E0E0` |
| Secondary accent (optional, for variety) | Warm gold | `#D4A574` |

**Typography**:
- Font family: `Microsoft YaHei, PingFang SC, Helvetica Neue, Arial, sans-serif`
- Titles: Bold, 28–32px
- Subtitles: 20–24px
- Body: 16–20px
- Monospace (for code/formulas): `Consolas, Menlo, monospace`

**Canvas**: 1280 x 720 (16:9) by default

### During the Strategist Phase (Eight Confirmations)

When presenting the Eight Confirmations to the user:

1. **Canvas format**: Pre-fill as `ppt169` (16:9)
2. **Page count**: Suggest based on content complexity, typically 15–25 slides
3. **Target audience**: Ask the user
4. **Style objective**: Pre-fill as "clean, professional, corporate"
5. **Color scheme**: Pre-fill as the Huawei theme above. Explicitly note this is the default and the user can override
6. **Icon usage**: Ask the user (or suggest light icon usage)
7. **Typography plan**: Pre-fill with the sans-serif stack above
8. **Image usage**: Ask the user

Present these as recommendations, wait for user confirmation, then proceed.

### During the Executor Phase

When generating SVG slides, ensure:
- Background is white `#FFFFFF`, not dark
- Primary accent color is Huawei Red `#CF0A2C`
- Footers contain only the page number
- All content quality rules from Phase 2 are followed
- Speaker notes include transition sentences and concept explanations

### Key Overrides to ppt-master Defaults

Since ppt-master's templates may default to dark themes, explicitly override:
- `background → #FFFFFF`
- `card backgrounds → #F5F5F5`
- `accent color → #CF0A2C`
- `text color → #333333`
- `footer → page number only`

---

## Phase 4: Quality Check

After all SVGs are generated but before post-processing (Step 7 of ppt-master), do a quick sanity check:

For each slide, verify:
- [ ] Has a concise title at the top
- [ ] New concepts are explained (on slide or in notes)
- [ ] Logical connection to the previous slide exists (check transition in notes)
- [ ] No overlapping elements
- [ ] Font sizes meet minimums (body >= 16px)
- [ ] Footer has only page number
- [ ] Color scheme is consistent (white bg, red accents)

If any slide fails, fix it before proceeding to post-processing.

---

## Handling User Overrides

The user may specify at any point:
- A different color scheme → use it, ignore Huawei defaults
- A specific template from ppt-master → use it
- A target page count → respect it
- Specific content to include or exclude → follow their instructions
- A different aspect ratio → adjust canvas accordingly

Always defer to explicit user preferences over the defaults in this skill.
