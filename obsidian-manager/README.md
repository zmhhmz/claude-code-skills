# Obsidian Manager 使用说明

## 概述

Obsidian Manager 是一个自动化笔记管理工具，可以帮助你：
- 智能分类笔记到对应文件夹
- 自动添加到待看内容索引
- 可选创建待办事项
- 识别 URL 来源并自动标注

## 核心理念

**笔记直接存放到最终分类文件夹**，待看内容.md 作为索引清单。

```
用户输入 → 分析分类 → 创建笔记到对应文件夹 → 添加索引到待看内容.md
```

## 文件结构

```
Obsidian Vault/
├── 00-系统/           # 管理文件
│   └── 使用说明.md
├── 01-计划/           # 待办和待看
│   ├── 待办事项.md
│   └── 待看内容.md     # 索引清单，指向实际笔记
├── 02-生活思考/       # 思考、生活、投资理财
├── 03-AI知识/         # AI、技术、教程
├── 04-商业/           # 商业内容
├── 05-论文/           # 学术论文
├── 06-项目/           # 项目管理
```

## 使用方式

### 1. 通过 Claude Code 直接使用（推荐）

```
# 保存链接（会分析 URL 来源，决定分类）
用户: 帮我把 https://www.youtube.com/watch?v=xxx 保存下来
→ 创建到 03-AI知识/
→ 添加到待看内容.md，标注 "来源: YouTube"

# 创建笔记
用户: 我有个想法，关于AI的发展
→ 创建到 02-生活思考/

# 保存论文
用户: 保存这篇论文 https://arxiv.org/abs/xxxx
→ 创建到 05-论文/
→ 添加到待看内容.md（论文章节）

# 指定分类
用户: 把这个保存到商业分类：关于SaaS的商业模式思考
→ 创建到 04-商业/
```

### 2. 命令行使用

```bash
# 基础使用
python3 ~/.claude/skills/obsidian-manager/obsidian_manager.py "笔记内容"

# 同时创建待办事项
python3 ~/.claude/skills/obsidian-manager/obsidian_manager.py "笔记内容" --todo

# 指定文件夹
python3 ~/.claude/skills/obsidian-manager/obsidian_manager.py "笔记内容" --folder "03-AI知识"

# 指定标题
python3 ~/.claude/skills/obsidian-manager/obsidian_manager.py "笔记内容" --title "自定义标题"
```

## 智能分类规则

| 关键词/特征 | 分类 | URL 来源识别 |
|------------|------|-------------|
| URL (YouTube) | 03-AI知识 | YouTube |
| URL (Twitter/X) | 03-AI知识 | Twitter |
| URL (B站) | 03-AI知识 | B站 |
| URL (GitHub) | 03-AI知识 | GitHub |
| URL (微信公众号) | 03-AI知识 | 微信公众号 |
| URL (Anthropic) | 03-AI知识 | Anthropic |
| URL (Substack) | 03-AI知识 | Substack |
| URL (arXiv) | 05-论文 | arXiv |
| 想法、思考、观点 | 02-生活思考 | - |
| 投资、理财、生活 | 02-生活思考 | - |
| 商业、创业、行业 | 04-商业 | - |
| 技术、编程、AI | 03-AI知识 | - |
| 论文、研究、Paper | 05-论文 | - |
| 项目、工程 | 06-项目 | - |

## 工作流程

### 保存链接流程
```
1. 用户: "帮我把 https://youtube.com/watch?v=xxx 保存下来"
2. Claude: 检测到 URL
3. 自动分析:
   - URL 来源: YouTube
   - 内容分类: AI知识
   - 目标文件夹: 03-AI知识/
4. 创建笔记: 03-AI知识/视频标题.md
5. 更新索引: 待看内容.md 添加条目，标注 "来源: YouTube"
```

### 创建笔记流程
```
1. 用户: "我有个想法，关于远程工作的未来"
2. Claude: 分析内容 → 分类: 生活思考
3. 自动:
   - 创建 02-生活思考/远程工作的未来.md
   - 添加到 待看内容.md
```

## 配置

修改 `obsidian_manager.py` 中的配置：

```python
VAULT_PATH = Path("/Users/zhouminghao/Documents/Obsidian Vault")
TODO_FILE = VAULT_PATH / "01-计划/待办事项.md"
TOREAD_FILE = VAULT_PATH / "01-计划/待看内容.md"
```

## 待看内容 vs 待办事项

|  | 待看内容.md | 待办事项.md |
|---|---|---|
| 用途 | 索引清单，记录所有待研究内容 | 跟踪需要执行的任务 |
| 链接 | 使用 `[[]]` 指向实际笔记 | 使用 `[[]]` 指向相关笔记/清单 |
| 更新 | 每次保存内容自动添加 | 用户主动选择是否添加 |

**重要**: 单条待看内容不需要单独创建待办事项。待看内容清单本身就是跟踪清单。

## 笔记模板

创建的笔记使用统一模板：

```markdown
# 标题

## 资料链接
URL（如果有）

## 来源
来源信息（如果有）

## 描述
待补充

## 学习要点
待补充

---
*创建时间: YYYY-MM-DD*
*标签: #分类*
```

## 未来优化

- [ ] URL 内容自动抓取（集成 agent-fetch）
- [ ] 专题分组（如 Claude Code 专题、Agent 专题）
- [ ] 批量整理功能
- [ ] 标签系统完善
- [ ] 笔记搜索功能
- [ ] 定期清理已完成待办
