---
name: generative-art
description: Creating generative and visual art through philosophy-driven expression. Supports two modes: (1) Interactive algorithmic art using p5.js with seeded randomness, or (2) Static visual art as PDF/PNG. Use this when users request creating art, posters, designs, algorithmic art, generative art, flow fields, particle systems, or visual compositions. Create original art rather than copying existing artists' work to avoid copyright violations.
license: Complete terms in LICENSE.txt
---

# Generative Art: Philosophy-Driven Creation

This skill unifies two approaches to art creation:

1. **Algorithmic/Interactive Mode** - p5.js generative art with real-time interaction
2. **Static/Visual Mode** - PDF/PNG visual design with print-quality output

Both modes share a unified philosophy-first approach.

## Two-Step Process

**Step 1: Philosophy Creation**
- Create an aesthetic/artistic philosophy (4-6 paragraphs)
- Express through form, space, color, composition, computational processes
- Emphasize craftsmanship and expert-level execution

**Step 2: Expression**
- Choose output mode based on user need
- Express the philosophy through the chosen medium

---

## Step 1: Philosophy Creation (Unified)

Create a PHILOSOPHY (not layouts or templates) that will be expressed through:

**For Algorithmic Art:**
- Computational processes, emergent behavior, mathematical beauty
- Seeded randomness, noise fields, organic systems
- Particles, flows, fields, forces
- Parametric variation and controlled chaos

**For Static Visual Art:**
- Form, space, color, composition
- Images, graphics, shapes, patterns
- Minimal text as visual accent

### THE CRITICAL UNDERSTANDING

- **What is received**: User input/instructions as a foundation, not a constraint
- **What is created**: A philosophy/aesthetic movement
- **What happens next**: Express it through the chosen medium

### HOW TO GENERATE A PHILOSOPHY

**Name the movement** (1-2 words): "Brutalist Joy" / "Quantum Harmonics" / "Emergent Stillness"

**Articulate the philosophy** (4-6 paragraphs):

For **Algorithmic** focus, express through:
- Computational processes and mathematical relationships
- Noise functions and randomness patterns
- Particle behaviors and field dynamics
- Temporal evolution and system states
- Parametric variation and emergent complexity

For **Visual** focus, express through:
- Space and form
- Color and material
- Scale and rhythm
- Composition and balance
- Visual hierarchy

**CRITICAL GUIDELINES:**
- **Avoid redundancy**: Each aspect mentioned once
- **Emphasize craftsmanship REPEATEDLY**: Must stress that the final work appears meticulously crafted, the product of deep expertise, someone at the absolute top of their field
- **Leave creative space**: Specific enough for direction, concise enough for interpretation

### ESSENTIAL PRINCIPLES

- **PHILOSOPHY FIRST**: Create an aesthetic worldview
- **MINIMAL TEXT**: Text is sparse, essential-only (static mode)
- **EXPERT CRAFTSMANSHIP**: Repeatedly emphasize master-level execution
- **PROCESS OVER PRODUCT**: Beauty emerges from the process (algorithmic mode)

**Output philosophy as a .md file.**

---

## Step 2: Expression - Choose Your Mode

### Mode A: Algorithmic/Interactive (p5.js)

**Best for**: Interactive art, real-time exploration, algorithmic systems

**Read the template first:**
```bash
Read ${SKILL_DIR}/templates/viewer.html
```

**Technical Requirements:**

```javascript
// Seeded randomness (Art Blocks pattern)
let seed = 12345;
randomSeed(seed);
noiseSeed(seed);

// Parameters that emerge from the philosophy
let params = {
  seed: 12345,
  // Quantities, scales, probabilities, ratios, angles, thresholds
};
```

**Output:**
- Single self-contained HTML artifact
- p5.js from CDN
- Interactive parameter controls
- Seed navigation (prev/next/random/jump)

**Canvas**: 1200 x 1200 standard

**Key Rules:**
- Use the viewer.html template as LITERAL STARTING POINT
- Keep Anthropic branding (UI, not art colors)
- Replace only the algorithm and parameter controls

### Mode B: Static/Visual (PDF/PNG)

**Best for**: Posters, print materials, static compositions

**Canvas Creation Guidelines:**

- Create single-page, highly visual, design-first PDF or PNG
- Use repeating patterns and perfect shapes
- Treat as "scientific bible" aesthetic — dense accumulation, systematic observation
- Add sparse, clinical typography
- Limited color palette, intentional and cohesive

**Typography:**
- Text always minimal and visual-first
- Most of the time, font should be thin
- Use fonts from `./canvas-fonts` directory
- Make typography part of the art itself

**Critical:**
- Nothing falls off the page or overlaps
- Every element contained with proper margins
- Check spacing carefully for professional execution

**Output:**
- Single downloadable .pdf or .png file
- Philosophy as .md file

---

## Choosing Between Modes

| Factor | Choose Algorithmic | Choose Static |
|--------|-------------------|--------------|
| User wants interaction | ✅ | ❌ |
| Real-time parameter exploration | ✅ | ❌ |
| Print/poster format | ❌ | ✅ |
| Single image output | ❌ | ✅ |
| Algorithmic systems emphasis | ✅ | ❌ |
| Visual composition emphasis | ❌ | ✅ |

---

## FINAL STEP: Refinement

**IMPORTANT**: The user may say "It isn't perfect enough. It must be pristine."

**To refine:**
- Avoid adding more graphics
- Refine what exists, make it extremely crisp
- Respect the philosophy and principles of minimalism
- Ask: "How can I make what's already here more of a piece of art?"

Take a second pass. Go back and refine/polish further to create a masterpiece.

---

## Resources

**Algorithmic Mode:**
- `${SKILL_DIR}/templates/viewer.html` - REQUIRED starting point
- `${SKILL_DIR}/templates/generator_template.js` - Best practices reference

**Static Mode:**
- `${SKILL_DIR}/canvas-fonts/` - Font library
---

*This skill unifies algorithmic-art and canvas-design approaches while preserving the unique strengths of each mode.*
