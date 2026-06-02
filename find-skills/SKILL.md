---
name: find-skills
description: Lists and searches all installed Claude Code skills with descriptions. Use when the user wants to see what skills are available, search for a specific skill by name or keyword, or get a summary of installed skills. Trigger on /find-skills or when user asks "what skills do I have", "show me my skills", "有哪些skill", "查看已安装的skill".
---

# Find Skills

**trigger**: /find-skills

## Usage

When the user invokes this skill:
1. Scan `~/.claude/skills/` for all skill directories
2. Read each `SKILL.md` file to extract name and description
3. Display results in a clean, formatted table

### Display Format

```
# Installed Skills

| Skill | Description |
|-------|-------------|
| frontend-design | Create distinctive, production-grade frontend interfaces |
| pdf | Extract text/tables from PDFs, merge, split, convert |
| ... | ... |

Total: X skills
```

### Search Mode

If user provides a keyword, filter skills by name/description containing that keyword:
- `/find-skills pdf` → show only PDF-related skills
- `/find-skills design` → show only design-related skills

## Implementation

Use bash commands to:
```bash
# Find all skill directories
find ~/.claude/skills -maxdepth 1 -type d ! -name "skills" ! -name ".*"

# Extract skill name and description
for dir in ~/.claude/sills/*/; do
  if [ -f "$dir/SKILL.md" ]; then
    grep -E "^description:" "$dir/SKILL.md"
  fi
done
```
