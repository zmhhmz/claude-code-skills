---
name: bilibili-user-videos
description: |
  获取B站UP主的视频列表。当用户提供 bilibili 用户空间链接或要求查看某UP主的投稿视频时触发。
  B站用户空间页面是纯SPA动态渲染，所有静态抓取工具均失败，本 skill 通过搜索API获取视频列表。
allowed-tools: Bash(curl *), Bash(tvly *), Bash(python3 *)
---

# Bilibili User Videos

B站用户空间页（`space.bilibili.com/{uid}/upload/video`）是纯SPA动态渲染，以下工具**全部失败**（已验证 2026-04-29）：
- Tavily extract → `Failed to fetch url`
- webReader / mcp__web_reader__webReader → 只拿到移动版空壳（"Ta还没有投过稿"）
- r.jina.ai 代理 → 超时
- x-reader → 只支持单个视频URL（BV号），不支持用户空间页
- B站API `/x/space/wbi/arc/search` → -352 风控校验失败（需WBI签名）
- B站API `/x/space/arc/search`（不带wbi） → -799 请求过于频繁
- RSSHub 公共实例 → 超时/无响应

**不要浪费时间尝试直接提取B站用户空间链接。**

## 工作流程

### 第一步：从URL提取UID

从用户提供的 `space.bilibili.com/{uid}/upload/video` 链接中提取UID数字。

### 第二步：通过搜索API获取视频列表

使用 `/x/web-interface/search/type` 接口——这是唯一不需要WBI签名且能按用户过滤的接口：

```bash
curl -s --connect-timeout 10 \
  "https://api.bilibili.com/x/web-interface/search/type?search_type=video&keyword={UP主昵称或UID}&mid={UID}&page=1&page_size=50" \
  -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36" \
  -H "Referer: https://search.bilibili.com/"
```

**关键参数：**
- `mid` = 用户UID（用于过滤，但搜索结果仍会混入其他用户视频，需二次过滤）
- `keyword` = UP主昵称（必须提供，否则搜索无结果）
- `page` / `page_size` = 分页控制

### 第三步：解析和过滤

```python
import json, re, html as htmlmod

data = json.loads(raw_json)
results = data.get('data', {}).get('result', [])
for r in results:
    if r.get('mid') == TARGET_UID:  # 二次过滤，只保留目标用户的视频
        title = re.sub(r'<[^>]+>', '', r.get('title', ''))  # 清除HTML标签
        title = htmlmod.unescape(title)  # 处理 &amp; 等 HTML 实体
        bvid = r.get('bvid', '')
        desc = r.get('description', '')
        play = r.get('play', 0)
```

**数据清洗注意事项：**
- title 含 `<em class="keyword">` 高亮标签 → 用 `re.sub(r'<[^>]+>', '', title)` 清除
- title 含 `&amp;` 等 HTML 实体 → 用 `html.unescape()` 处理
- 搜索结果混入其他用户视频 → 必须用 `mid == UID` 二次过滤

### 第四步（备选）：翻页获取更多

如果第一页目标用户视频数 = 50，可能有更多，继续翻页：
```bash
# page=2, page=3 ... 直到某页无目标用户视频为止
```

## 快速判断

| 情况 | 操作 |
|------|------|
| B站用户空间链接（含UID） | 提取UID → 搜索API → mid过滤 |
| 用户说"某个UP主的视频" | 先搜索获取UID → 同上 |
| B站单个视频链接 | 用 x-reader 或 tvly extract，不走本 skill |
