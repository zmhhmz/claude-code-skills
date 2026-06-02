---
name: knowledge-base-updater
description: 修改或扩展现有知识库的内容，包括新增模块、新增主题、重新生成文档。触发词包括"给XX知识库加"、"修改XX知识库"、"更新XX知识库"、"给XX知识库新增模块"、"重新生成XX知识库的"。
---

# Knowledge Base Updater

修改或扩展现有知识库的内容。支持新增模块、新增主题/子主题、重新生成指定文档。

## 触发条件

当用户说：
- "给XX知识库新增一个模块"
- "给XX知识库加一些关于XXX的内容"
- "修改XX知识库"
- "更新XX知识库"
- "重新生成XX知识库的模块XX"
- "XX知识库缺少XXX方面的内容"

## 知识库位置

所有知识库在 `/Users/zhouminghao/Documents/Obsidian Vault/06-项目/` 下，每个知识库目录结构：
```
{主题}知识体系/
├── knowledge/
│   ├── catalog.json          ← 目录索引（核心文件）
│   ├── 01-模块名/            ← Markdown 文档
│   ├── 02-模块名/
│   └── ...
├── scripts/
│   └── gen_knowledge_doc.py  ← 文档生成脚本（通用版）
├── README.md
└── progress.json
```

## catalog.json 格式（必须严格遵循）

```json
{
  "title": "{主题}知识体系",
  "version": "1.0.0",
  "modules": [
    {
      "id": "01",
      "title": "模块名",
      "dir": "01-模块名",
      "icon": "📚",
      "topics": [
        {
          "id": "01-01",
          "title": "主题名",
          "file": "01-模块名/主题名.md",
          "children": [
            {"id": "01-01-01", "title": "子主题名", "file": "01-模块名/子主题名.md"}
          ]
        }
      ]
    }
  ]
}
```

**ID 规则**：模块 `01`，主题 `01-01`，子主题 `01-01-01`。新增内容必须延续现有编号。

## 文档生成方式

**默认方式**：使用 `kb-doc-writer` subagent（`~/.claude/agents/kb-doc-writer.md`）生成文档，支持按需联网调研。

**大批量备用**（>50 篇）：可使用 Python 脚本 `${SKILL_DIR}/scripts/gen_knowledge_doc.py`：
```bash
python3 "${SKILL_DIR}/scripts/gen_knowledge_doc.py" \
  --topic "{主题}" \
  --project-dir "{项目路径}" \
  --modules XX \
  --concurrency 2
```

**增量安全**：已存在且内容 >100 字节的文档自动跳过，不会覆盖已有内容。

## 工作流程

### 场景 1：新增模块

1. 确定新模块编号（延续现有最大编号 +1）
2. 设计主题和子主题结构（参考用户描述，可用 `/tavily-search` 搜索补充）
3. 编辑 `catalog.json`，在 `modules` 数组末尾追加新模块
4. 创建对应目录 `knowledge/XX-模块名/`
5. Spawn `kb-doc-writer` subagent 生成新模块的文档（**必须使用 `run_in_background: true`**）：
   - Read `template.json` 获取 output_spec 等配置
   - 构建新模块的 outline 文本
   - 提取叶子节点和含子主题的节点
   - Phase 1：spawn subagent 生成叶子文档（`run_in_background: true`）
   - 用 `TaskOutput(block=true, timeout=600000)` 等待 Phase 1 全部完成
   - Phase 2：spawn subagent 生成目录导航文档（`run_in_background: true`）
   - 用 `TaskOutput` 等待 Phase 2 完成
   - subagent prompt 格式参见 `knowledge-base-generator` SKILL.md 步骤 4
   - **仅记录完成状态，不读取完整输出**，避免上下文膨胀
6. 更新 `README.md` 中的模块统计表
7. 抽查 1 篇文档质量（参见下方质量检查清单）

### 场景 2：新增主题/子主题到现有模块

1. 确定新主题编号（延续模块内现有最大编号 +1）
2. 编辑 `catalog.json`，在对应模块的 `topics` 数组中追加
3. Spawn `kb-doc-writer` subagent 生成新主题的文档（**必须使用 `run_in_background: true`**）：
   - Read `template.json` 获取配置
   - 通常只需 1 个 subagent 即可（文档数量少）
   - 用 `TaskOutput(block=true, timeout=600000)` 等待完成，仅记录状态不读完整输出
   - subagent prompt 格式参见 `knowledge-base-generator` SKILL.md 步骤 4
4. 更新 `README.md`

### 场景 3：重新生成指定文档

1. 删除目标 `.md` 文件（或清空内容使其 <100 字节）
2. Spawn `kb-doc-writer` subagent 重新生成（指定该文档信息，**`run_in_background: true`**）
3. 用 `TaskOutput(block=true, timeout=600000)` 等待完成，仅记录状态不读完整输出

### 场景 4：删除内容

1. 从 `catalog.json` 中移除对应条目
2. 删除对应的 `.md` 文件
3. 注意：删除模块后，后续模块编号不必重排（跳跃编号是允许的）
4. 更新 `README.md`

## 注意事项

- 编辑 `catalog.json` 后务必验证 JSON 格式正确：`python3 -c "import json; json.load(open('knowledge/catalog.json'))"`
- 新增内容后 Curato 会自动识别（重启 App 或切换知识库即可）
- `--topic` 参数必须与该知识库的原有主题一致（如 "AI Infra 模型部署服务"、"Rust 编程"）
- **文档模板**：subagent 会读取项目根目录下的 `template.json`，章节结构由模板决定。若无 `template.json` 则使用内置技术类模板
- **extra_instructions**：`template.json` 中的 `extra_instructions` 字段会被注入到 subagent prompt 中作为额外写作指引。新增模块/主题时如需调整指引，可编辑此字段
- 二级主题（含子主题）生成目录式导航文章（500-1000 字），三级子主题生成教学文档（2000-4000 字）
- subagent 采用两阶段生成：Phase 1 先生成叶子文档，Phase 2 再生成目录导航文档（Read 子主题概述作为上下文）
- **大批量备用**：如果新增模块包含大量文档（>300 篇），可改用 Python 脚本 `${SKILL_DIR}/scripts/gen_knowledge_doc.py` 生成以节省时间
- **防幻觉**：生成 subagent 的 prompt 中已包含防幻觉指令。新增模块/主题时，如果主题涉及特定技术领域，在构建 subagent prompt 时应强调"不确定的技术细节必须用 tvly search 验证"
- **延伸阅读链接**：subagent prompt 中已包含延伸阅读链接要求。确保 subagent 为「延伸阅读/延伸资源/延伸学习/延伸探索」章节中的每个资源搜索真实链接（用 `tvly search`），至少 2/3 的资源应附带真实可访问 URL
- **图片搜索与嵌入**：subagent 可用以下流程为文档添加可视化内容：
  1. **Wikimedia Commons 多轮搜图**（首选）：⚠️ 必须用英文关键词
     - **精确搜索**：`search-images "{子主题核心英文词} diagram OR architecture" --limit 5 --json`
     - **放宽搜索**：`search-images "{子主题核心英文词}" --limit 8`（去掉 diagram 限定）
     - **上位概念搜索**：`search-images "{更宽泛英文词} diagram OR overview"`（如 "SQL JOIN" → "relational database query"）
     - **关联概念搜索**：`search-images "{相邻主题英文词}"`（同模块其他子主题可能共享图片）
     - 从搜索结果中选择最相关的 1-2 张图片
  2. **下载图片**：`python3 ~/.claude/skills/obsidian-manager/obsidian_manager.py save-image --url "图片URL" --filename "{主题ID}-描述.png" --target-dir "{项目路径}/images/"`
  3. **嵌入文档**：`![{描述}](../../images/{主题ID}-描述.png)`
  4. 若 4 轮 Wikimedia 搜索全部无结果，可用 `tvly search "{子主题} visualization" --max-results 3 --json` 搜索含图页面作为备用
  5. 最终兜底：ASCII 图示或 Markdown 表格
  - 不涉及可视化的主题可跳过
- **章节编号规则**：跳过可选章节时，后续章节保持模板定义的原始编号（如跳过第 4 节后，第 5 节仍写 `## 5.`，不能改成 `## 4.`）。subagent prompt 的 ⛔ 禁止清单中必须包含此规则
- **图片路径验证**：嵌入图片路径必须是 `../../images/`（两个 `../`），因为文档在 `knowledge/XX-模块/` 下，images 在项目根。subagent 完成后应 grep 检查 `../images/` 并修正为 `../../images/`

## Obsidian 链接格式规范

**重要**：生成或修改文档时，所有内部链接必须遵循 Obsidian Markdown 格式规范：

- **文件名包含空格**：必须使用尖括号格式
  ```markdown
  ❌ 错误：[Token 级 KV 压缩原理](Token 级 KV 压缩原理.md)
  ✅ 正确：[Token 级 KV 压缩原理](<Token 级 KV 压缩原理.md>)
  ```

- **文件名不含空格**：可使用标准格式或尖括号格式
  ```markdown
  ✅ 标准格式：[基础概念](基础概念.md)
  ✅ 尖括号格式：[基础概念](<基础概念.md>)
  ```

**通用建议**：为避免错误，所有内部链接统一使用尖括号格式：`[文本](<文件名.md>)`

## 质量检查清单

修改完成后，抽查 1–2 篇文档验证：

- [ ] 三级子主题的章节结构符合 `template.json` 中 `output_spec` 的定义（必写章节均存在）
- [ ] 二级主题目录文章包含子主题摘要和跳转链接，内容与实际子主题文档一致
- [ ] 抽查文档体现了模块上下文（如引用相邻主题 ID、说明主题间衔接关系）
- [ ] 可选章节根据主题性质被合理跳过或包含（由模板中的条件规则决定）
- [ ] 术语首次出现使用「中文（English）」格式
- [ ] 文档字数在 `--words-min` 和 `--words-max` 范围内
- [ ] **所有内部链接遵循 Obsidian 格式规范**（文件名含空格时使用 `<filename.md>` 尖括号格式）
- [ ] **延伸阅读章节中至少 2/3 的资源附带真实可访问链接**（抽查文档验证）
- [ ] 抽查文档包含来自搜索结果的具体信息（不是纯训练数据输出的泛泛而谈）
- [ ] 抽查文档体现了社区视角（如实际使用经验、批判性观点）
- [ ] 抽查文档具有自包含可理解性（核心技术概念解释到位，读者无需参考外部资料）
- [ ] **涉及可视化的文档已提供可视化内容**（ASCII图 / 外部可视化链接 / 嵌入图片），不能整节为空
