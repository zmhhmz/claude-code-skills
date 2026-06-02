---
name: read
description: Invoke when given any URL, web page link, paper title, or PDF to read. Fetches the content as clean Markdown via proxy cascade and saves to Downloads. Not for local text files or source code already in the repo. Also handles paper titles (no URL) by searching and reading via hf papers.
metadata:
  version: "3.10.0"
---

# Read: Fetch Any URL or PDF as Markdown

Prefix your first line with 🥷 inline, not as its own paragraph.


Convert any URL, paper title, or local PDF to clean Markdown and save it. No analysis, no summary, no discussion of the content unless explicitly asked.

## Routing

| Input | Method |
|-------|--------|
| Paper title only (no URL) | Search via `tvly search "paper title arxiv"` to find arXiv URL, extract ID, then `hf papers read <id>` |
| `arxiv.org/abs/XXXX.XXXXX` or `arxiv.org/pdf/XXXX.XXXXX` | Extract arXiv ID, run `hf papers read <id>` |
| `huggingface.co/papers/XXXX.XXXXX` | Extract paper ID (the arXiv ID segment), run `hf papers read <id>` |
| `mp.weixin.qq.com` | `tvly extract` first, fallback to `r.jina.ai` proxy if Tavily returns empty |
| `.pdf` URL or local PDF path | PDF extraction |
| GitHub URLs (`github.com`, `raw.githubusercontent.com`) | Prefer raw content or `gh` first. Use `tvly extract` only as fallback. |
| Everything else | `tvly extract "URL" --json` (Tavily). Fallback to `r.jina.ai` proxy if Tavily fails. |

### Paper Title Detection

When the input looks like a paper title (no URL, no file path, contains academic keywords like "Attention Is All You Need" or a phrase that sounds like a research paper):
1. Run `tvly search "<paper title> arxiv" --json` to find the arXiv link
2. Extract the arXiv ID from the search result URL (e.g. `XXXX.XXXXX` from `arxiv.org/abs/XXXX.XXXXX`)
3. If arXiv link found → proceed with `hf papers read <id>`
4. If no arXiv link found → fall back to `tvly extract` on the best matching URL from search results

After routing, for arXiv / HuggingFace papers: run `hf papers read <id>` (the `hf` binary is at `/Users/zhouminghao/.local/bin/hf`). For `tvly extract` method: run `tvly extract "URL" --json` and extract the Markdown content from the result. For proxy fallback: prepend `https://r.jina.ai/` to the URL and fetch.

## Output Format

```
Title:  {title}
Author: {author} (if available)
Source: {platform}
URL:    {original url}

Content
{full Markdown, truncated at 200 lines if long}
```

## Saving

Save to `~/Downloads/{title}.md` with YAML frontmatter by default.
Skip only if user says "just preview" or "don't save". Tell the user the saved path.

If `~/Downloads/{title}.md` already exists, append `-1`, `-2`, etc., to the filename. Never overwrite an existing file without explicit confirmation.

## Hard Rules

- **Do not summarize or analyze the content.** Your job is conversion and storage, not interpretation.
- **Never overwrite without confirmation.** If the target filename already exists, use an auto-incremented suffix.
- **Stop after the save report.** Do not suggest follow-up actions ("Would you like me to summarize?", "Next, you could...") unless the user asks.

## Gotchas

| What happened | Rule |
|---------------|------|
| Fetched a paywalled article and returned a login page as Markdown | Inspect the first 10 lines for paywall signals ("Subscribe", "Sign in", "Continue reading"). If found, stop and warn the user. Do not save the login page. |
| `tvly extract` returned empty for a JS-heavy site | Try `r.jina.ai` proxy as fallback before giving up. |
| Network failures | Prepend local proxy env vars if available and retry once. |
| Long content | `| head -n 200` to preview first; mention truncation when reporting the save. |
| Local fallback tools returned JSON | Extract the Markdown-bearing field. Raw JSON is not a valid final output for `/read`. |
| All methods failed | Stop and tell the user what was tried and what failed. Suggest opening the URL in a browser or providing an alternative. Do not silently return empty or partial results. |
