#!/usr/bin/env python3
"""
知识库批量生成知识文档脚本（通用版）

使用智谱 AI 的 Anthropic 兼容 API (claude-haiku) 批量生成教学级知识文档。
支持任意主题，通过 --topic 指定领域，--project-dir 指定项目根目录。

用法：
    # 向后兼容：在 AI Infra 项目内运行
    python3 gen_knowledge_doc.py --modules 01 02

    # 通用模式：指定主题和项目目录
    python3 gen_knowledge_doc.py --topic "Rust 编程" --project-dir /path/to/project --modules 01 02
"""

import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock

from anthropic import Anthropic

# ── 配置 ──────────────────────────────────────────────

DEFAULT_PROJECT_ROOT = Path(__file__).resolve().parent.parent
SETTINGS_PATH = Path.home() / ".claude" / "settings.json"

MODEL = "claude-haiku-4-5-20251001"
DEFAULT_WORDS_MIN = 2000
DEFAULT_WORDS_MAX = 4000
MAX_RETRIES = 3
RETRY_DELAY = 10
API_CALL_INTERVAL = 0.3

print_lock = Lock()
progress_stats = {"done": 0, "failed": 0, "total": 0}

# 运行时配置（由 resolve_config() 填充）
PROJECT_ROOT = DEFAULT_PROJECT_ROOT
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"
CATALOG_PATH = KNOWLEDGE_DIR / "catalog.json"
TOPIC = "AI Infra 模型部署服务"
WORDS_MIN = DEFAULT_WORDS_MIN
WORDS_MAX = DEFAULT_WORDS_MAX
TEMPLATE = None  # 由 load_template() 填充


def safe_print(msg: str):
    with print_lock:
        print(msg, flush=True)


def resolve_config(args):
    """根据命令行参数解析运行时配置。"""
    global PROJECT_ROOT, KNOWLEDGE_DIR, CATALOG_PATH, TOPIC, WORDS_MIN, WORDS_MAX

    if args.project_dir:
        PROJECT_ROOT = Path(args.project_dir).resolve()
    else:
        PROJECT_ROOT = DEFAULT_PROJECT_ROOT

    KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"
    CATALOG_PATH = KNOWLEDGE_DIR / "catalog.json"

    if args.topic:
        TOPIC = args.topic

    if args.words_min:
        WORDS_MIN = args.words_min
    if args.words_max:
        WORDS_MAX = args.words_max


def load_template():
    """从项目根目录加载 template.json，不存在则使用内置默认模板。"""
    global TEMPLATE
    template_path = PROJECT_ROOT / "template.json"
    if template_path.exists():
        TEMPLATE = json.loads(template_path.read_text(encoding="utf-8"))
        safe_print(f"[INFO] 已加载自定义模板: {template_path}")
    else:
        TEMPLATE = None
        safe_print("[INFO] 使用内置默认模板")


def build_system_prompt() -> str:
    if TEMPLATE:
        role = TEMPLATE["role"].replace("{TOPIC}", TOPIC)
        audience = TEMPLATE.get("audience", "")
        notes = "\n".join(f"- {n}" for n in TEMPLATE.get("style_notes", []))
    else:
        role = f"{TOPIC}领域的技术文档工程师"
        audience = "有编程基础但对该子领域陌生的读者"
        notes = ""

    style_specific = f"- 面向{audience}" if audience else ""
    code_rule = "- 代码块必须标注语言类型\n" if not TEMPLATE else ""
    extra = ""
    if TEMPLATE and TEMPLATE.get("extra_instructions"):
        extra = f"\n额外指引：\n{TEMPLATE['extra_instructions']}\n"

    return f"""你是{role}。将每个知识点写成独立可读的教学文档。

写作原则：
- 首次出现的术语给出「中文（English）」格式
- 每个知识点严格聚焦自身范围，引用其他知识点时只写「（详见 XX-XX）」
{style_specific}
- 全部使用中文输出
{notes}
{extra}
输出规则：
- 直接输出 Markdown 正文，不用 ```markdown``` 包裹
{code_rule}- 不要输出「以下是文档」等开场白，直接从一级标题开始"""


def _default_output_spec() -> str:
    """内置默认模板（技术类），无 template.json 时使用。"""
    return f"""章节 1–2 和 5–6 为必写。章节 3–4 为可选：
- 若主题涉及架构/流程/组件交互 → 写第 3 节（ASCII 图）和第 4 节（代码）
- 若主题偏概念/理论/历史 → 可用表格、时间线替代图示，用伪代码或命令示例替代代码
- 若纯文字已够清晰 → 直接跳过，字数分配给第 2 节

各节结构：
## 1. 概述（~200 字）
是什么、为什么重要、在{TOPIC}大图中的位置。1 句话衔接上下主题。

## 2. 核心概念（600–1000 字）
分层讲解，每个子概念给出准确定义。术语首次出现用「中文（English）」。

## 3. 图示 / 可视化（可选，400–600 字）
ASCII 架构图或流程图 + 逐层解释。或用对比表格 / 时间线替代。可跳过。

## 4. 代码 / 实操示例（可选，400–600 字）
1–2 个贴近生产的示例，附中文注释。或用配置片段 / 命令行示例替代。可跳过。

## 5. 实战要点（300–500 字）
- 要点列表格式，每条 2–3 句
- 包含常见陷阱和最佳实践

## 6. 延伸阅读（100–200 字）
3–5 个资源（项目、论文、博客、官方文档），每个附 1 句说明。"""


def build_prompt_template() -> str:
    if TEMPLATE:
        output_spec = TEMPLATE["output_spec"].replace("{TOPIC}", TOPIC)
        table_rule = TEMPLATE.get("table_rule", "对比多种方案时用 Markdown 表格，末列给出明确推荐。")
    else:
        output_spec = _default_output_spec()
        table_rule = "对比多种方案时用 Markdown 表格，末列给出明确推荐。"

    return f"""为「{{topic_title}}」撰写一篇教学文档。总字数 {{words_min}}–{{words_max}} 字。

<context>
模块：{{module_title}}
父主题：{{parent_title}}
当前主题：{{topic_title}}（ID: {{topic_id}}）
</context>

<sibling_topics>
{{module_outline_marked}}
</sibling_topics>

<scope>
只写「{{topic_title}}」本身的内容。涉及相邻主题时标注 ID 即可，如「（详见 01-03）」。
概述中用 1 句话说明本主题在上下主题之间的位置。
</scope>

<output_spec>
{output_spec}

<table_rule>
{table_rule}
</table_rule>
</output_spec>"""


def build_prompt(module_title: str, parent_title: str, topic_title: str,
                 topic_id: str, module_outline_marked: str = "") -> str:
    return build_prompt_template().format(
        module_title=module_title,
        parent_title=parent_title,
        topic_title=topic_title,
        topic_id=topic_id,
        module_outline_marked=module_outline_marked,
        words_min=WORDS_MIN,
        words_max=WORDS_MAX,
    )


def build_topic_prompt_template() -> str:
    if TEMPLATE and "topic_nav" in TEMPLATE:
        nav = TEMPLATE["topic_nav"]
        overview = nav["overview"]
        nav_item = nav["nav_item"]
        path = nav["path"]
        prohibited = nav.get("prohibited", "")
    else:
        overview = "本主题涵盖什么、为什么重要、学完后能达到什么水平。1 句话衔接上下主题。"
        nav_item = "基于提供的概述内容，用 2-3 句话概括该子主题的核心要点和学完后的收获。"
        path = "建议的学习顺序、前置知识和注意事项。"
        prohibited = "不要写代码示例或 ASCII 架构图。"

    return f"""为「{{topic_title}}」撰写一篇目录式导航文档。该主题包含 {{child_count}} 个子主题。

<context>
模块：{{module_title}}
当前主题：{{topic_title}}（ID: {{topic_id}}）
</context>

<children_docs>
以下是各子主题文档的概述内容，请基于这些内容撰写导航摘要：

{{children_summaries}}
</children_docs>

<sibling_topics>
{{module_outline_marked}}
</sibling_topics>

<output_spec>
这是一篇导航型文档（非教学文档）。结构如下：

## 1. 主题概述（~200 字）
{overview}

## 2. 子主题导航
为每个子主题写一段（50-80 字）：

### [子主题标题](<子主题文件名>)
注意：所有 .md 链接必须使用尖括号格式 `<filename.md>`，无论文件名是否包含空格。
{nav_item}

## 3. 学习路径（~100 字）
{path}

总字数：500-1000 字。{prohibited}
</output_spec>"""


def build_topic_prompt(module_title: str, topic_title: str, topic_id: str,
                       module_outline_marked: str, children_summaries: str,
                       child_count: int) -> str:
    return build_topic_prompt_template().format(
        module_title=module_title,
        topic_title=topic_title,
        topic_id=topic_id,
        module_outline_marked=module_outline_marked,
        children_summaries=children_summaries,
        child_count=child_count,
    )


# ── API 调用 ──────────────────────────────────────────

client = None
call_lock = Lock()
last_call_time = 0


def get_api_config() -> tuple[str, str]:
    """从环境变量或 ~/.claude/settings.json 获取 API 配置。"""
    api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ZHIPU_API_KEY")
    base_url = os.environ.get("ANTHROPIC_BASE_URL")
    if api_key and base_url:
        return api_key, base_url

    if SETTINGS_PATH.exists():
        settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        env = settings.get("env", {})
        api_key = api_key or env.get("ANTHROPIC_AUTH_TOKEN", "")
        base_url = base_url or env.get("ANTHROPIC_BASE_URL", "")
        if api_key and base_url:
            return api_key, base_url

    safe_print("[ERROR] 未找到 API 配置")
    sys.exit(1)


def init_client():
    global client
    api_key, base_url = get_api_config()
    client = Anthropic(api_key=api_key, base_url=base_url)
    safe_print(f"[INFO] API 基地址: {base_url}")
    safe_print(f"[INFO] 主题: {TOPIC}")


def fix_obsidian_links(content: str, known_files: dict[str, str] | None = None) -> str:
    """修复 Markdown 内部链接为 Obsidian 兼容格式。

    处理三种常见错误：
    1. 含空格的文件名缺少尖括号：[text](file name.md) → [text](<file name.md>)
    2. %20 URL 编码：[text](file%20name.md) → [text](<file name.md>)
    3. 连字符替代空格（如果 known_files 提供）：[text](file-name.md) → [text](<file name.md>)
    """
    def _fix_link(m: re.Match) -> str:
        target = m.group(1)
        if target.startswith("http"):
            return m.group(0)

        # 解码 %20
        decoded = target.replace("%20", " ")

        # 如果提供了已知文件映射，尝试通过连字符版本匹配
        if known_files and decoded not in known_files.values():
            hyphen_key = decoded.replace(" ", "-")
            if hyphen_key in known_files:
                decoded = known_files[hyphen_key]

        # 统一使用尖括号格式
        return f"](<{decoded}>)"

    return re.sub(r"\]\(([^)]*\.md)\)", _fix_link, content)


def call_api(prompt: str, retries: int = MAX_RETRIES) -> str:
    global last_call_time
    system_prompt = build_system_prompt()
    for attempt in range(1, retries + 1):
        try:
            with call_lock:
                now = time.time()
                wait = last_call_time + API_CALL_INTERVAL - now
                if wait > 0:
                    time.sleep(wait)
                last_call_time = time.time()

            response = client.messages.create(
                model=MODEL,
                max_tokens=4096,
                system=system_prompt,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
            )
            return response.content[0].text
        except Exception as e:
            safe_print(f"  [RETRY {attempt}/{retries}] API 调用失败: {e}")
            if attempt < retries:
                time.sleep(RETRY_DELAY * attempt)
            else:
                raise RuntimeError(f"API 调用失败，已重试 {retries} 次: {e}")


# ── 目录解析 ──────────────────────────────────────────

def build_module_outline(mod: dict) -> str:
    """构建模块内所有主题的缩进列表，用于 prompt 中的上下文。"""
    lines = []
    for topic in mod["topics"]:
        lines.append(f"- {topic['id']}: {topic['title']}")
        for child in topic.get("children", []):
            lines.append(f"  - {child['id']}: {child['title']}")
    return "\n".join(lines)


def extract_doc_nodes(catalog: dict, module_ids: list[str]) -> list[dict]:
    """从 catalog.json 提取指定模块的所有文档节点（含父主题和子主题）。

    每个 node 携带 module_outline（同模块所有主题列表）和
    module_outline_marked（标注当前节点位置），供 prompt 使用。
    """
    nodes = []
    for mod in catalog["modules"]:
        if mod["id"] not in module_ids:
            continue
        module_title = mod["title"]
        outline = build_module_outline(mod)

        for topic in mod["topics"]:
            outline_marked = _mark_current_in_outline(outline, topic["id"])
            children_list = [{"id": c["id"], "title": c["title"], "file": c["file"]}
                            for c in topic.get("children", [])]
            nodes.append({
                "id": topic["id"],
                "title": topic["title"],
                "file": topic["file"],
                "module_title": module_title,
                "parent_title": module_title,
                "topic_title": topic["title"],
                "topic_id": topic["id"],
                "module_outline": outline,
                "module_outline_marked": outline_marked,
                "has_children": bool(children_list),
                "children": children_list,
            })
            for child in topic.get("children", []):
                outline_marked = _mark_current_in_outline(outline, child["id"])
                nodes.append({
                    "id": child["id"],
                    "title": child["title"],
                    "file": child["file"],
                    "module_title": module_title,
                    "parent_title": topic["title"],
                    "topic_title": child["title"],
                    "topic_id": child["id"],
                    "module_outline": outline,
                    "module_outline_marked": outline_marked,
                    "has_children": False,
                    "children": [],
                })
    return nodes


def _mark_current_in_outline(outline: str, current_id: str) -> str:
    """在 outline 中标注当前节点（追加 ← 当前标记）。"""
    lines = outline.split("\n")
    result = []
    for line in lines:
        if line.strip().startswith(f"{current_id}:"):
            result.append(line + "  ← 当前")
        else:
            result.append(line)
    return "\n".join(result)


def extract_child_summary(file_path: Path) -> str:
    """读取子主题文档，提取「概述」章节内容作为摘要上下文。"""
    if not file_path.exists():
        return ""
    text = file_path.read_text(encoding="utf-8")
    match = re.search(r"## 1\.\s+.*\n(.*?)(?=\n## |\Z)", text, re.DOTALL)
    if match:
        summary = match.group(1).strip()[:300]
        return summary if summary else "(概述内容为空)"
    return "(未找到概述章节)"


# ── 文档生成 ──────────────────────────────────────────

def generate_doc(node: dict) -> bool:
    """生成单个文档，返回是否成功。"""
    file_path = KNOWLEDGE_DIR / node["file"]

    if file_path.exists() and file_path.stat().st_size > 100:
        safe_print(f"[SKIP] {node['file']} (已存在)")
        with print_lock:
            progress_stats["done"] += 1
        return True

    file_path.parent.mkdir(parents=True, exist_ok=True)

    prompt = build_prompt(
        node["module_title"],
        node["parent_title"],
        node["topic_title"],
        node["topic_id"],
        node.get("module_outline_marked", ""),
    )

    try:
        content = call_api(prompt)
        header = f"# {node['title']}\n\n> **模块**: {node['module_title']} | **父主题**: {node['parent_title']} | **ID**: {node['id']}\n\n---\n\n"
        file_path.write_text(header + content, encoding="utf-8")
        char_count = len(content)
        safe_print(f"[OK] {node['file']} ({char_count} 字) [{progress_stats['done'] + 1}/{progress_stats['total']}]")
        with print_lock:
            progress_stats["done"] += 1
        return True
    except Exception as e:
        safe_print(f"[FAIL] {node['file']}: {e}")
        with print_lock:
            progress_stats["failed"] += 1
        return False


def generate_topic_doc(node: dict) -> bool:
    """为二级主题（有子主题）生成目录式导航文档。"""
    file_path = KNOWLEDGE_DIR / node["file"]

    if file_path.exists() and file_path.stat().st_size > 100:
        safe_print(f"[SKIP] {node['file']} (已存在)")
        with print_lock:
            progress_stats["done"] += 1
        return True

    file_path.parent.mkdir(parents=True, exist_ok=True)

    summaries = []
    for child in node["children"]:
        child_path = KNOWLEDGE_DIR / child["file"]
        summary = extract_child_summary(child_path)
        child_filename = Path(child["file"]).name
        summaries.append(f"### {child['id']}: {child['title']}\n文件：{child_filename}\n{summary}")

    children_summaries = "\n\n".join(summaries)

    prompt = build_topic_prompt(
        node["module_title"],
        node["topic_title"],
        node["topic_id"],
        node.get("module_outline_marked", ""),
        children_summaries,
        len(node["children"]),
    )

    try:
        content = call_api(prompt)
        content = fix_obsidian_links(content)
        header = f"# {node['title']}\n\n> **模块**: {node['module_title']} | **ID**: {node['id']}\n\n---\n\n"
        file_path.write_text(header + content, encoding="utf-8")
        char_count = len(content)
        safe_print(f"[OK-TOPIC] {node['file']} ({char_count} 字) [{progress_stats['done'] + 1}/{progress_stats['total']}]")
        with print_lock:
            progress_stats["done"] += 1
        return True
    except Exception as e:
        safe_print(f"[FAIL] {node['file']}: {e}")
        with print_lock:
            progress_stats["failed"] += 1
        return False

def main():
    parser = argparse.ArgumentParser(description="知识库文档批量生成（通用版）")
    parser.add_argument("--modules", nargs="+", default=["01", "02"], help="模块 ID")
    parser.add_argument("--concurrency", type=int, default=2, help="并发数")
    parser.add_argument("--retry", type=int, default=MAX_RETRIES, help="重试次数")
    parser.add_argument("--dry-run", action="store_true", help="只列出不生成")
    parser.add_argument("--project-dir", type=str, default=None,
                        help="知识库项目根目录（默认为脚本上级目录）")
    parser.add_argument("--topic", type=str, default=None,
                        help="知识库主题名（如 'Rust 编程'），用于动态生成提示词")
    parser.add_argument("--words-min", type=int, default=None, help="文档最小字数")
    parser.add_argument("--words-max", type=int, default=None, help="文档最大字数")
    args = parser.parse_args()

    resolve_config(args)
    load_template()

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    nodes = extract_doc_nodes(catalog, args.modules)

    leaf_nodes = [n for n in nodes if not n["has_children"]]
    parent_nodes = [n for n in nodes if n["has_children"]]

    safe_print(f"{'='*60}")
    safe_print(f"知识库文档生成器 — {TOPIC}")
    safe_print(f"{'='*60}")
    safe_print(f"项目目录: {PROJECT_ROOT}")
    safe_print(f"模块: {args.modules}")
    safe_print(f"叶子文档（三级子主题 + 无子主题的二级主题）: {len(leaf_nodes)}")
    safe_print(f"目录文档（含子主题的二级主题）: {len(parent_nodes)}")
    safe_print(f"待生成文档总数: {len(nodes)}")
    safe_print(f"并发数: {args.concurrency}")
    safe_print(f"模型: {MODEL}")
    safe_print(f"{'='*60}")

    if args.dry_run:
        safe_print(f"\n── Phase 1: 叶子文档（{len(leaf_nodes)} 篇）──")
        for i, node in enumerate(leaf_nodes, 1):
            exists = (KNOWLEDGE_DIR / node["file"]).exists()
            status = "已存在" if exists else "待生成"
            safe_print(f"  {i:3d}. [{status}] {node['file']} — {node['title']}")
        safe_print(f"\n── Phase 2: 目录文档（{len(parent_nodes)} 篇）──")
        for i, node in enumerate(parent_nodes, 1):
            exists = (KNOWLEDGE_DIR / node["file"]).exists()
            status = "已存在" if exists else "待生成"
            child_count = len(node["children"])
            safe_print(f"  {i:3d}. [{status}] {node['file']} — {node['title']} ({child_count} 子主题)")
        return

    progress_stats["total"] = len(nodes)
    init_client()

    start_time = time.time()

    # Phase 1: 并发生成叶子文档
    safe_print(f"\n── Phase 1: 生成叶子文档 ──")
    with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
        futures = {executor.submit(generate_doc, node): node for node in leaf_nodes}
        for future in as_completed(futures):
            future.result()

    # Phase 2: 顺序生成目录文档（依赖 Phase 1 的子主题文档）
    safe_print(f"\n── Phase 2: 生成目录文档 ──")
    for node in parent_nodes:
        generate_topic_doc(node)

    elapsed = time.time() - start_time
    safe_print(f"\n{'='*60}")
    safe_print(f"生成完成！")
    safe_print(f"  成功: {progress_stats['done']}")
    safe_print(f"  失败: {progress_stats['failed']}")
    safe_print(f"  总计: {progress_stats['total']}")
    safe_print(f"  耗时: {elapsed:.1f}s")
    safe_print(f"{'='*60}")


if __name__ == "__main__":
    main()
