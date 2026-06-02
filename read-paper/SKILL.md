---
name: read-paper
description: >
  Read any research paper (arXiv link, arXiv ID, PDF URL, or local PDF) and produce a
  Heilmeier-style catechism analysis.
  Use this skill whenever the user shares a research paper and asks to read, summarize,
  analyze, review, or critically assess it. Trigger on phrases like "read this paper",
  "analyze this paper", "summarize this paper", "给我讲讲这篇论文", "读一下这篇论文",
  "论文总结", "这篇论文讲了什么", "review this paper", "give me a Heilmeier analysis",
  or when the user simply drops an arXiv link / PDF link / paper title into the chat
  with little explanation. Also trigger when the user shares a DOI. Do NOT trigger for
  non-academic articles, blog posts, news, or general web content.
---

# Read Paper (Heilmeier Analysis)

Read a research paper end-to-end and produce a single Heilmeier-style catechism analysis
that is both a faithful summary and a critical review.

## Language: Chinese (中文)

**All analysis text must be written in Chinese**, with the following exceptions kept in English:
- Technical terms with no widely accepted Chinese translation (e.g., Attention, Transformer, Mamba, softmax, kernel trick, perplexity)
- Named methods and models (e.g., HedgeMamba, Hedgehog, Pythia)
- Proper nouns (author names, institution names, dataset names, benchmark names)
- Mathematical symbols and formulas
- The seven question headers should use bilingual format: `## 1. 你想做什么？(What are you trying to do?)`

All connecting prose, explanations, analysis, and opinions must be in Chinese.

## Step 1: Acquire the paper

Always read the paper fresh. Never rely on memory of the paper, even if the title looks familiar.

### Route A: arXiv papers (arxiv.org links, arXiv IDs like `2401.12345`, alphaxiv links)

1. Extract the paper ID from input:

| Input | Paper ID |
| ----- | ------- |
| `https://arxiv.org/abs/2401.12345` | `2401.12345` |
| `https://arxiv.org/pdf/2401.12345` | `2401.12345` |
| `https://alphaxiv.org/overview/2401.12345` | `2401.12345` |
| `2401.12345v2` | `2401.12345v2` |
| `2401.12345` | `2401.12345` |

2. Try AlphaXiv API:

```bash
curl -s "https://api.alphaxiv.org/papers/v3/{PAPER_ID}"
```

Extract `versionId` from the response. If 404, paper not indexed; fall through to Route C.

3. Fetch AI overview:

```bash
curl -s "https://api.alphaxiv.org/papers/v3/{VERSION_ID}/overview/en"
```

Response fields (in priority order):
- `intermediateReport` -- structured text, best for LLM consumption. Use this first.
- `summary` -- contains `summary`, `originalProblem`, `solution`, `keyInsights`, `results`
- `overview` -- full markdown blog post (human-readable)

4. If overview fields are insufficient for the user's question, fetch full text:

```bash
curl -s "https://alphaxiv.org/abs/{PAPER_ID}.md"
```

5. If AlphaXiv returns no data at all, fall through to Route C.

### Route B: Local PDF files

Use the `pdf` skill to extract text from the local PDF.

### Route C: Online PDFs, DOIs, or fallback

Use `tvly extract` to get the content:

```bash
tvly extract "URL" --json
```

For DOIs, resolve to URL first: `https://doi.org/{DOI}` then extract.

If extraction fails, tell the user the paper could not be retrieved and ask for an alternative.

### Reading priority

If the paper is long, prioritize: abstract, introduction, method/theory, experiments, conclusion.
Skim related work only if useful for Question 2.

## Step 2: Answer the seven Heilmeier questions

Answer each question as a labeled `##` subsection, in order. Each question has specific rules
about whether your own evaluation is allowed and whether external citations are allowed.
Read the rules carefully before writing each subsection.

### Question 1. What are you trying to do?

Open with a one-sentence statement of the paper's contribution written for a smart
non-specialist, with absolutely no jargon. Ban acronyms and any technical term a
first-year undergrad would not know. If a term of art is unavoidable, define it
parenthetically in plain words. Then add one or two sentences expanding the objective
in slightly more technical language.

- Opinions allowed: **no**. Stay faithful to the paper.
- External citations allowed: **no**.

### Question 2. What is the problem, how is it done today, and what are the limits of current practice?

Describe the real-world or scientific problem the paper addresses, then give a brief
overview of how the field handles it at the time of the paper, and what the limitations
are. This is meant to be a self-contained landscape paragraph, not a literature review.
Cover the main competing approaches in plain prose.

- Opinions allowed: a **small amount**, only if it sharpens the framing of the limits.
- External citations allowed: **no**. Just give an overview from the paper and general knowledge.

### Question 3. What is new in the approach, and why will it succeed?

This is the technical heart. Cover, in this order:

1. The central technical move that distinguishes the paper from prior work.
2. The key mathematical objects and formulation. Include the main equation or two, define
   every symbol, use display math with `\left` and `\right` for brackets, keep inline math
   on one line, and prefer standard LaTeX notation.
3. How the proposed method actually solves the problem mechanically.
4. The paper's own claim about why the approach will succeed.

- Opinions allowed: **no**. This subsection is strictly about what the paper says and proposes.
- External citations allowed: **no**.

### Question 4. Who cares? If successful, what difference does it make?

Discuss the impact: which communities benefit, what becomes possible, and whether this
paper has actually shifted the field since publication.

- Opinions allowed: **yes**. This is one of the questions where your judgment matters most.
- External citations allowed: **yes**, and encouraged when assessing post-publication impact
  (adoption by other groups, follow-up papers, deployment). Every external citation must
  come from a web search or tavily search you actually ran in this turn.

### Question 5. What are the risks?

Cover both the risks the paper itself acknowledges and the ones you see independently.
Be concrete: contamination, reward hacking, failure modes, narrow benchmarks, scaling,
reproducibility.

- Opinions allowed: **yes**.
- External citations allowed: **yes**, when an outside source materially supports a risk claim.

### Question 6. How much will it cost?

Interpret as compute, data, engineering effort, or deployment cost, depending on the paper.
State which interpretation you are using. Pull whatever numbers the paper provides (token
counts, batch sizes, GPU hours, data volumes) and translate into a rough sense of
"what would it take to reproduce this".

- Opinions allowed: **yes**, especially for the "what would it take to reproduce" framing.
- External citations allowed: **yes**. Be careful not to conflate this paper's costs with
  related work by the same authors.

### Question 7. What are the experiments and results?

Cover the experimental setup (benchmarks, datasets, baselines, metrics, ablations) and the
headline results. This answers "what are the criteria for success and did the paper meet
them". Note any conspicuous gap between claims and evidence.

- Opinions allowed: **small amount**, only for noting gaps between claims and evidence.
- External citations allowed: **no**.

## Attribution rules (apply across all questions)

The user must always be able to tell paper content apart from your own analysis. In any
subsection where opinions are allowed, prefix every personal judgment with one of:
**"In my opinion,"**, **"My analysis is that,"**, **"My read is,"**, or an equivalent
first-person marker. Never blur the line. In subsections where opinions are not allowed
(questions 1 and 3), do not use these markers at all.

## Citation rules (apply across all questions)

Every external citation must come from a `tvly search` or web search you actually ran in
this turn. No citations from memory. One carve-out: if the paper itself cites a prior work
and you are exactly repeating what the paper says about that cited work, you may mention
it without a search. The moment you add anything beyond what the paper literally says,
search and cite the result.

When you do search, cite the source inline so the user can follow up.

## Format and readability

Return everything as a single inline markdown response. Use one top-level header naming
the paper, then a `##` header per question.

Optimize for **scannability**, not prose density. The reader is a researcher skimming on
a screen, not reading an essay. Apply these rules:

1. **Short paragraphs.** 2 to 4 sentences per paragraph, almost never more. If a paragraph
   grows past 4 sentences, split it or convert part of it into a list.
2. **Use bullets and numbered lists wherever the content is naturally enumerable.** Risks,
   ablations, benchmark results, baselines, contributions, follow-up works, design choices,
   costs, failure modes -- all of these should be lists, not prose.
3. **Lead each question with a one-sentence answer in plain text**, then expand. The reader
   should be able to skim only the lead sentences and still get the gist of the whole analysis.
4. **Bold the key terms, numbers, and named methods sparingly.** Headline benchmark scores,
   named algorithms, dataset sizes, the central technical move. Do not bold whole sentences.
5. **Italics for paper-section markers** (e.g., *Method.*, *Data pipeline.*, *Ablations.*)
   when grouping content inside a question.
6. **Math stays in display blocks** with surrounding sentences, but symbol-heavy explanations
   should be broken into bullets when there are more than 3 symbols to define.

### Math formatting rules

- Use `\left` and `\right` for display brackets.
- Keep inline math on one line.
- Define every symbol you introduce.
- Prefer standard LaTeX notation.
- For curly-brace delimiters, use `\lbrace` and `\rbrace`, not `\{` and `\}`.

### No dashes

Do not use em-dashes or en-dashes anywhere. Use commas, semicolons, parentheses, or new
sentences instead.

## What NOT to do

- Do not produce a separate "Summary" section before the catechism. The catechism IS the summary.
- Do not put personal evaluation in questions 1 or 3.
- Do not invent numbers, baselines, or experimental results that are not in the paper.
- Do not insert citations from memory.
- Do not conflate this paper with related work by the same authors when stating costs or results.
- Do not analyze a paper you have not actually read this turn.
- Do not use em-dashes or en-dashes. Use commas, semicolons, parentheses, or new sentences.
