---
name: skill-update-checker
description: Check and update installed Claude Code skills from GitHub. Use this skill whenever the user asks about skill updates, checking for new versions of skills, syncing skills from GitHub, or managing skill sources. Also trigger when the user mentions "skills are outdated", "update my skills", "check skill versions", or wants to know which skills have changed upstream.
---

# Skill Update Checker

Detect and apply updates for Claude Code skills installed from GitHub.

## How it works

Two categories of skills:
- **Git-tracked** (cloned via `git clone`) — auto-detectable via `git fetch`, auto-updatable via `git pull`
- **Non-git** (downloaded as files) — need manual source registration, then tracked via GitHub API commit hash comparison

## Commands

### Check for updates

```bash
~/.claude/scripts/skill-update-check.sh check
```

Reports which skills are up-to-date and which have upstream changes. Run this first before any update.

### Apply updates

```bash
~/.claude/scripts/skill-update-check.sh update
```

Pulls latest changes for all outdated git-tracked skills. Non-git skills require manual re-download.

### List all skills with status

```bash
~/.claude/scripts/skill-update-check.sh list
```

Shows every skill, grouped by git-tracked vs non-git, with source URLs.

### Register a non-git skill's source

```bash
~/.claude/scripts/skill-source add <skill-name> <github-url>
```

This lets the checker track the skill's upstream repo for changes via GitHub API. After registering, the next `check` will record a baseline hash, and subsequent checks will detect if the upstream has new commits.

### Manage registered sources

```bash
~/.claude/scripts/skill-source show     # list all registered sources
~/.claude/scripts/skill-source remove <name>  # unregister a source
```

## Typical workflow

1. User asks about skill updates → run `check`
2. If updates found, ask user whether to apply → run `update`
3. If non-git skills have no source registered, suggest running `skill-source add` and offer to help find the GitHub URL

## Files

- Scripts: `~/.claude/scripts/skill-update-check.sh`, `~/.claude/scripts/skill-source`
- Source registry: `~/.claude/scripts/skill-sources.json`
- Hash markers (non-git): `~/.claude/skills/<name>/.source_hash`
