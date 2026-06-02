#!/usr/bin/env python3
"""
Obsidian Manager - 智能笔记管理工具
"""
import os
import re
import json
import urllib.parse
import urllib.request
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, List, Tuple

# 配置
VAULT_PATH = Path("/Users/zhouminghao/Documents/Obsidian Vault")
TODO_FILE = VAULT_PATH / "01-计划/待办事项.md"
TOREAD_FILE = VAULT_PATH / "01-计划/待看内容.md"
IMAGES_FOLDER = VAULT_PATH / "图片"
OCR_SCRIPT = Path.home() / ".claude/skills/paddleocr-text-recognition/scripts/ocr_caller.py"

# 分类映射
CATEGORY_MAP = {
    "技术": "03-AI知识",
    "学习": "03-AI知识",
    "知识": "03-AI知识",
    "ai": "03-AI知识",
    "llm": "03-AI知识",
    "claude": "03-AI知识",
    "agent": "03-AI知识",
    "论文": "05-论文",
    "paper": "05-论文",
    "思考": "02-生活思考",
    "想法": "02-生活思考",
    "生活": "02-生活思考",
    "理财": "02-生活思考",
    "商业": "04-商业投资",
    "创业": "04-商业投资",
    "投资": "04-商业投资",
    "项目": "06-项目",
}


class ObsidianManager:
    def __init__(self):
        self.vault_path = VAULT_PATH
        self.ensure_structure()

    def ensure_structure(self):
        """确保必要的文件夹和文件存在"""
        folders = [
            "00-系统", "01-计划", "02-生活思考", "03-AI知识",
            "04-商业投资", "05-论文", "06-项目"
        ]
        for folder in folders:
            (self.vault_path / folder).mkdir(exist_ok=True)

        # 确保图片文件夹存在
        IMAGES_FOLDER.mkdir(exist_ok=True)

        # 确保系统文件存在
        if not TODO_FILE.exists():
            self.create_todo_file()
        if not TOREAD_FILE.exists():
            self.create_toread_file()

    def create_todo_file(self):
        """创建待办事项文件"""
        content = """# 待办事项

## 📅 今日重点

## 📆 本周计划

## 🎯 长期目标

## ✅ 已完成

---
*创建时间: {date}*
""".format(date=datetime.now().strftime("%Y-%m-%d"))
        TODO_FILE.write_text(content, encoding="utf-8")

    def create_toread_file(self):
        """创建待看内容文件"""
        content = """# 待看内容

## 📚 AI知识
<!-- AI、LLM、技术、工具相关 -->

## 📖 商业投资
<!-- 商业、行业、创业相关 -->

## 🎬 生活思考
<!-- 生活、思考、感悟 -->

## 📄 论文
<!-- 学术论文研究 -->

## 💡 想法研究
<!-- 需要深入研究的想法或话题 -->

---
*创建时间: {date}*

## 使用说明
- 每个待看条目应链接到具体笔记
- 标记来源: `- 来源: Twitter/网站/推荐`
- 标记优先级: `- 优先级: 🔴高/🟡中/🟢低`
- 看完后可在对应条目打勾完成
""".format(date=datetime.now().strftime("%Y-%m-%d"))
        TOREAD_FILE.write_text(content, encoding="utf-8")

    def detect_category(self, content: str, url: Optional[str] = None) -> Dict:
        """智能检测分类

        工作流程：
        1. 分析内容/URL 决定最终分类
        2. 创建笔记到对应文件夹
        3. 在待看内容.md 中添加索引条目（如果是待看类型）
        """
        content_lower = content.lower()

        # URL 来源检测
        url_source = None
        if url:
            if "youtube.com" in url or "youtu.be" in url:
                url_source = "YouTube"
            elif "twitter.com" in url or "x.com" in url:
                url_source = "Twitter"
            elif "bilibili.com" in url:
                url_source = "B站"
            elif "mp.weixin.qq.com" in url:
                url_source = "微信公众号"
            elif "github.com" in url:
                url_source = "GitHub"
            elif "anthropic.com" in url:
                url_source = "Anthropic"
            elif "substack.com" in url:
                url_source = "Substack"
            elif "arxiv.org" in url:
                url_source = "arXiv"

        # 论文检测（优先级最高）
        if any(kw in content_lower for kw in ["论文", "paper", "arxiv", "研究", "综述", "实验"]):
            return {"folder": "05-论文", "category": "论文", "url_source": url_source}

        # 关键词检测（URL 也会进行内容分析）
        if any(kw in content_lower for kw in ["想法", "思考", "观点", "感悟", "觉得", "认为"]):
            return {"folder": "02-生活思考", "category": "生活思考", "url_source": url_source}

        if any(kw in content_lower for kw in ["投资", "理财", "股票", "基金", "财务",
                                                "商业", "创业", "公司", "行业", "市场", "融资"]):
            return {"folder": "04-商业投资", "category": "商业投资", "url_source": url_source}

        if any(kw in content_lower for kw in ["技术", "编程", "开发", "代码", "教程",
                                                "claude", "agent", "ai", "llm", "openai",
                                                "模型", "深度学习", "机器学习"]):
            return {"folder": "03-AI知识", "category": "AI知识", "url_source": url_source}

        if any(kw in content_lower for kw in ["项目", "工程"]):
            return {"folder": "06-项目", "category": "项目", "url_source": url_source}

        # 默认分类
        return {"folder": "02-生活思考", "category": "生活思考", "url_source": url_source}

    def detect_toread_section(self, content: str) -> str:
        """检测待看内容应该放在哪个章节"""
        content_lower = content.lower()

        if any(kw in content_lower for kw in ["论文", "paper", "arxiv", "研究"]):
            return "论文"
        if any(kw in content_lower for kw in ["技术", "编程", "开发", "代码", "教程", "ai", "llm"]):
            return "AI知识"
        if any(kw in content_lower for kw in ["商业", "创业", "公司", "行业", "市场"]):
            return "商业投资"
        if any(kw in content_lower for kw in ["投资", "理财", "股票"]):
            return "生活思考"

        return "想法研究"

    def generate_filename(self, title: str, category: str) -> str:
        """生成文件名"""
        # 移除特殊字符
        clean_title = re.sub(r'[<>:"/\\|?*]', '', title)
        # 限制长度
        if len(clean_title) > 50:
            clean_title = clean_title[:50]
        return f"{clean_title}.md"

    def create_note(
        self,
        title: str,
        content: str,
        folder: str,
        url: Optional[str] = None,
        source: Optional[str] = None,
        tags: Optional[List[str]] = None,
        summary: Optional[str] = None,
        key_points: Optional[str] = None,
        raw_content: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Path:
        """创建笔记 - 增强版，保留更多信息

        Args:
            title: 笔记标题
            content: 核心内容（简要描述）
            folder: 目标文件夹
            url: 资料链接
            source: 来源平台
            tags: 标签列表
            summary: 详细摘要（搜索、研究后的总结）
            key_points: 关键要点（多条信息）
            raw_content: 原始完整内容（完整保留）
            metadata: 额外元数据（作者、日期等）
        """
        filename = self.generate_filename(title, folder)
        filepath = self.vault_path / folder / filename

        # 生成标签
        tag_list = tags or []
        tag_str = " ".join(f"#{tag}" for tag in tag_list)

        # 构建元数据区域
        metadata_str = ""
        if metadata:
            for key, value in metadata.items():
                if value:
                    metadata_str += f"- {key}: {value}\n"

        # 生成笔记内容（完整版模板）
        note_content = f"""# {title}

---

## 📌 资源信息
"""
        if url:
            note_content += f"- **链接**: {url}\n"
        if source:
            note_content += f"- **来源**: {source}\n"
        if metadata_str:
            note_content += metadata_str

        note_content += f"""
- **创建时间**: {datetime.now().strftime("%Y-%m-%d %H:%M")}
"""

        if tag_list:
            note_content += f"- **标签**: {' '.join(f'#{tag}' for tag in tag_list)}\n"

        note_content += """
---

## 📝 核心描述

"""

        # 核心内容
        note_content += f"{content}\n"

        # 详细摘要（如果有）
        if summary:
            note_content += f"""

---

## 📋 详细摘要

{summary}
"""

        # 关键要点（如果有）
        if key_points:
            note_content += f"""

---

## 🎯 关键要点

{key_points}
"""

        # 原始内容（如果有，用于完整保留）
        if raw_content:
            note_content += f"""

---

## 📄 原始内容（完整记录）

{raw_content}
"""

        note_content += """

---

## 💭 待补充

- [ ] 深度理解
- [ ] 个人思考
- [ ] 实践应用
- [ ] 相关链接

---
"""

        filepath.write_text(note_content, encoding="utf-8")
        return filepath

    def add_to_toread(
        self,
        note_title: str,
        section: str,
        url: Optional[str] = None,
        source: Optional[str] = None,
        priority: str = "🟡中"
    ) -> None:
        """添加到待看清单"""
        content = TOREAD_FILE.read_text(encoding="utf-8")

        # 找到对应的章节
        section_pattern = f"## {section}"
        if section_pattern not in content:
            # 如果章节不存在，添加它
            content += f"\n## {section}\n"

        # 在章节后添加新条目
        new_entry = f"- [ ] [[{note_title}]] - 优先级: {priority}"
        if source:
            new_entry += f" | 来源: {source}"

        # 插入新条目
        lines = content.split("\n")
        insert_index = len(lines)

        for i, line in enumerate(lines):
            if line.startswith(section_pattern):
                # 找到章节位置，找到下一个章节或文件末尾
                for j in range(i + 1, len(lines)):
                    if lines[j].startswith("##") or lines[j].startswith("---"):
                        insert_index = j
                        break
                else:
                    insert_index = len(lines)
                break

        lines.insert(insert_index, new_entry)
        TOREAD_FILE.write_text("\n".join(lines), encoding="utf-8")

    def add_to_todo(self, note_title: str, priority: str = "🟡中", section: str = "今日重点") -> None:
        """添加到待办事项"""
        content = TODO_FILE.read_text(encoding="utf-8")

        # 找到对应的章节
        section_pattern = f"## {section}"
        if section_pattern not in content:
            # 如果章节不存在，添加到今日重点
            section = "今日重点"
            section_pattern = "## 📅 今日重点"

        # 生成新待办
        new_entry = f"\n- [ ] [[{note_title}]] 优先级: {priority}"

        # 插入新条目
        lines = content.split("\n")
        insert_index = len(lines)

        for i, line in enumerate(lines):
            if line.startswith(section_pattern):
                for j in range(i + 1, len(lines)):
                    if lines[j].startswith("##") or lines[j].startswith("---"):
                        insert_index = j
                        break
                else:
                    insert_index = len(lines)
                break

        lines.insert(insert_index, new_entry.strip())
        TODO_FILE.write_text("\n".join(lines), encoding="utf-8")

    def save_image(self, image_url: str, filename: Optional[str] = None, target_dir: Optional[Path] = None) -> Optional[Path]:
        """保存图片到指定文件夹

        Args:
            image_url: 图片URL或本地路径
            filename: 可选的文件名，如果不提供则自动生成
            target_dir: 目标目录，默认为 IMAGES_FOLDER

        Returns:
            保存后的图片路径，失败返回None
        """
        try:
            dest_dir = target_dir or IMAGES_FOLDER
            dest_dir.mkdir(parents=True, exist_ok=True)

            # 如果是URL，下载图片
            if image_url.startswith("http"):
                if not filename:
                    parsed_url = urllib.parse.urlparse(image_url)
                    original_name = Path(parsed_url.path).name
                    if not original_name or '.' not in original_name:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"image_{timestamp}.jpg"
                    else:
                        filename = original_name

                filepath = dest_dir / filename

                import ssl
                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
                req = urllib.request.Request(image_url, headers={"User-Agent": "CuratoKB/1.0"})
                with urllib.request.urlopen(req, context=ctx) as resp:
                    filepath.write_bytes(resp.read())
                return filepath

            # 如果是本地路径，复制图片
            else:
                source_path = Path(image_url)
                if not source_path.exists():
                    return None

                if not filename:
                    filename = source_path.name

                filepath = dest_dir / filename

                import shutil
                shutil.copy2(source_path, filepath)
                return filepath

        except Exception as e:
            print(f"保存图片失败: {e}")
            return None

    def search_images(self, query: str, limit: int = 5) -> List[Dict]:
        """搜索 Wikimedia Commons 图片

        Args:
            query: 搜索词（支持中英文）
            limit: 返回数量上限

        Returns:
            图片信息列表 [{"title", "url", "width", "height", "mime"}]
        """
        import ssl

        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        params = urllib.parse.urlencode({
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrnamespace": "6",
            "gsrlimit": str(min(limit * 3, 30)),
            "prop": "imageinfo",
            "iiprop": "url|size|mime",
            "format": "json",
        })
        url = f"https://commons.wikimedia.org/w/api.php?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": "CuratoKB/1.0"})

        try:
            with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
                data = json.loads(resp.read())
        except Exception as e:
            print(f"搜索图片失败: {e}")
            return []

        results = []
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            if "imageinfo" not in page:
                continue
            info = page["imageinfo"][0]
            mime = info.get("mime", "")
            width = info.get("width", 0)
            title = page.get("title", "").replace("File:", "")

            if not mime.startswith("image/"):
                continue
            if "svg" in mime:
                continue
            if "tiff" in mime:
                continue
            if width < 200 or width > 4000:
                continue
            lower_title = title.lower()
            if any(skip in lower_title for skip in ("icon", "logo", "favicon", "flag", "coat_of_arms")):
                continue

            results.append({
                "title": title,
                "url": info["url"],
                "width": width,
                "height": info.get("height", 0),
                "mime": mime,
            })

        results.sort(key=lambda r: (0 if "png" in r["mime"] else 1, -r["width"]))
        return results[:limit]

    def analyze_image_with_ocr(self, image_path: Path) -> Optional[str]:
        """使用PaddleOCR分析图片

        Args:
            image_path: 图片路径

        Returns:
            OCR识别的文本内容，失败返回None
        """
        try:
            if not OCR_SCRIPT.exists():
                print(f"OCR脚本不存在: {OCR_SCRIPT}")
                return None

            # 调用OCR脚本
            result = subprocess.run(
                [
                    "python3",
                    str(OCR_SCRIPT),
                    "--file-path", str(image_path),
                    "--pretty"
                ],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode == 0:
                # 解析JSON输出
                import json
                ocr_result = json.loads(result.stdout)
                if ocr_result.get("ok"):
                    return ocr_result.get("text", "")
                else:
                    error = ocr_result.get("error", {})
                    print(f"OCR分析失败: {error}")
                    return None
            else:
                print(f"OCR脚本执行失败: {result.stderr}")
                return None

        except subprocess.TimeoutExpired:
            print("OCR分析超时")
            return None
        except Exception as e:
            print(f"OCR分析异常: {e}")
            return None

    def process_and_embed_image(
        self,
        image_url: str,
        caption: str = "",
        use_ocr: bool = True,
        filename: Optional[str] = None
    ) -> Tuple[str, Optional[str]]:
        """处理图片并生成笔记中的嵌入代码

        Args:
            image_url: 图片URL或本地路径
            caption: 图片说明文字
            use_ocr: 是否使用OCR分析图片
            filename: 可选的文件名

        Returns:
            (markdown嵌入代码, OCR分析结果)
        """
        # 保存图片
        image_path = self.save_image(image_url, filename)
        if not image_path:
            return "", None

        # 生成相对路径 (从任意笔记文件夹到图片文件夹)
        relative_path = f"../图片/{image_path.name}"

        # 生成markdown嵌入代码
        md_code = f"![{caption}]({relative_path})"

        # OCR分析
        ocr_result = None
        if use_ocr:
            ocr_result = self.analyze_image_with_ocr(image_path)

        return md_code, ocr_result

    def process_input(
        self,
        user_input: str,
        create_todo: bool = False,
        summary: Optional[str] = None,
        key_points: Optional[str] = None,
        raw_content: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """处理用户输入 - 增强版

        工作流程：
        1. 检测 URL 并分析来源
        2. 分析内容决定分类
        3. 创建笔记到对应文件夹（支持详细内容）
        4. 添加到待看内容.md 索引
        5. 可选：创建待办事项
        """
        # 检测URL
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, user_input)
        url = urls[0] if urls else None

        # 移除URL后的内容作为笔记内容/标题
        content = re.sub(url_pattern, '', user_input).strip()

        # 如果内容为空，使用URL作为内容
        if not content and url:
            content = "待研究内容"

        # 检测分类（包括URL来源分析）
        category_info = self.detect_category(content, url)
        folder = category_info["folder"]
        url_source = category_info.get("url_source")

        # 生成标题
        title = content[:50] if len(content) <= 50 else content[:50]

        # 创建笔记（支持详细内容）
        filepath = self.create_note(
            title=title,
            content=content,
            folder=folder,
            url=url,
            source=url_source,
            tags=[category_info.get("category", "笔记")],
            summary=summary,
            key_points=key_points,
            raw_content=raw_content,
            metadata=metadata
        )

        result = {
            "filepath": str(filepath),
            "title": title,
            "folder": folder,
            "category": category_info.get("category", ""),
        }

        # 添加到待看清单（所有内容都会添加）
        self.add_to_toread(
            note_title=title,
            section=category_info.get("category", "AI知识"),
            source=url_source
        )
        result["added_to_toread"] = True

        # 如果需要，添加到待办
        if create_todo:
            self.add_to_todo(note_title=title)
            result["added_to_todo"] = True

        return result


def main():
    """CLI入口 - 增强版"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Obsidian笔记管理工具 - 完整保留所有信息",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command")

    # --- save-image 子命令 ---
    save_img_parser = subparsers.add_parser(
        "save-image",
        help="保存图片到 Obsidian Vault 图片文件夹",
        description="下载网络图片到 Obsidian Vault/图片/ 并输出 Markdown 嵌入代码",
    )
    save_img_parser.add_argument("--url", required=True, help="图片 URL")
    save_img_parser.add_argument("--filename", help="保存的文件名（不含路径）")
    save_img_parser.add_argument(
        "--caption", default="", help="图片说明（嵌入代码的 alt 文本）"
    )
    save_img_parser.add_argument(
        "--depth",
        type=int,
        default=1,
        help="嵌入代码的相对路径深度（1=../图片/，4=../../../../图片/），默认 1",
    )
    save_img_parser.add_argument(
        "--target-dir",
        help="目标图片目录（覆盖默认的 Vault/图片/），用于知识库图片隔离存储",
    )

    # --- search-images 子命令 ---
    search_img_parser = subparsers.add_parser(
        "search-images",
        help="搜索 Wikimedia Commons 图片",
        description="搜索 Wikimedia Commons 上的教育/技术图片，返回可直接下载的图片 URL",
    )
    search_img_parser.add_argument("query", help="搜索词（支持中英文）")
    search_img_parser.add_argument("--limit", type=int, default=5, help="返回数量上限（默认 5）")
    search_img_parser.add_argument("--json", action="store_true", dest="json_output", help="输出 JSON 格式")

    # --- 默认笔记创建（无子命令时） ---
    parser.add_argument("content", nargs="?", help="笔记核心内容（简要描述）")
    parser.add_argument("--title", help="指定标题（默认使用content前50字符）")
    parser.add_argument("--folder", help="指定文件夹")
    parser.add_argument("--todo", action="store_true", help="同时创建待办事项")
    parser.add_argument("--url", help="资料链接")
    parser.add_argument("--source", help="来源平台")
    parser.add_argument("--summary", help="详细摘要（搜索、研究后的总结）")
    parser.add_argument("--key-points", help="关键要点（多条信息，可用\\n分隔）")
    parser.add_argument("--raw-content", help="原始完整内容（完整保留，可用文件读取）")
    parser.add_argument("--tags", help="标签（逗号分隔，如: AI,技术,论文）")
    parser.add_argument("--author", help="作者")
    parser.add_argument("--pub-date", help="发布日期")

    args = parser.parse_args()
    manager = ObsidianManager()

    # --- save-image 处理 ---
    if args.command == "save-image":
        target_dir = Path(args.target_dir) if args.target_dir else None
        image_path = manager.save_image(args.url, args.filename, target_dir=target_dir)
        if image_path:
            if target_dir:
                folder_name = target_dir.name
                prefix = "../" * args.depth
                embed = f"![{args.caption}]({prefix}{folder_name}/{image_path.name})"
            else:
                prefix = "../" * args.depth
                embed = f"![{args.caption}]({prefix}图片/{image_path.name})"
            print(f"✅ 图片已保存: {image_path}")
            print(f"📎 嵌入代码: {embed}")
        else:
            print("❌ 图片保存失败")
            raise SystemExit(1)
        return

    # --- search-images 处理 ---
    if args.command == "search-images":
        results = manager.search_images(args.query, limit=args.limit)
        if args.json_output:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            if not results:
                print("未找到相关图片")
            else:
                for i, r in enumerate(results, 1):
                    print(f"{i}. {r['title']} ({r['width']}x{r['height']}, {r['mime']})")
                    print(f"   {r['url']}")
        return

    # --- 笔记创建（无子命令） ---
    if not args.content:
        parser.print_help()
        return

    # 处理标签
    tags = None
    if args.tags:
        tags = [t.strip() for t in args.tags.split(",")]

    # 处理元数据
    metadata = {}
    if args.author:
        metadata["作者"] = args.author
    if args.pub_date:
        metadata["发布日期"] = args.pub_date

    if args.folder:
        folder = args.folder
        title = args.title or args.content[:50]
        filepath = manager.create_note(
            title=title,
            content=args.content,
            folder=folder,
            url=args.url,
            source=args.source,
            tags=tags,
            summary=args.summary,
            key_points=args.key_points,
            raw_content=args.raw_content,
            metadata=metadata if metadata else None
        )
        print(f"✅ 笔记已创建: {filepath}")

        if args.raw_content:
            print(f"📊 原始内容: {len(args.raw_content)} 字符")
        if args.summary:
            print(f"📋 摘要: {len(args.summary)} 字符")
        if args.key_points:
            points = args.key_points.split('\\n') if '\\n' in args.key_points else [args.key_points]
            print(f"🎯 要点: {len(points)} 条")

    else:
        result = manager.process_input(
            user_input=args.content,
            create_todo=args.todo,
            summary=args.summary,
            key_points=args.key_points,
            raw_content=args.raw_content,
            metadata=metadata if metadata else None
        )
        output = [f"✅ 笔记已创建: {result['filepath']}"]

        if result.get("added_to_toread"):
            output.append("📋 已添加到待看清单")
        if result.get("added_to_todo"):
            output.append("📝 已添加到待办事项")

        print("\n".join(output))


if __name__ == "__main__":
    main()
