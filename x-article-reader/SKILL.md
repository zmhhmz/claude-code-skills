---
name: x-article-reader
description: |
  读取 X (Twitter) 长文章内容（x.com/*/article/* 格式链接）。优先尝试 Tavily 提取，
  失败后降级到 CDP 浏览器模式（复用用户 Chrome 登录态）获取完整内容。
allowed-tools: Bash(tvly *), Bash(curl *), Bash(node *)
---

# X Article Reader

X 长文章（`x.com/*/article/*`）有时需要登录才能查看，但部分文章可被 Tavily 成功提取。
工作流：**先试 Tavily，失败再降级 CDP**。

注意：普通推文（`x.com/*/status/*`）通常可以用 Tavily 提取，本文档仅针对 **article** 格式。

## 工作流程

### 第一步（优先）：Tavily 提取

```bash
# 直接用 Tavily 尝试提取（替换 URL）
tvly extract "https://x.com/HiTw93/article/XXXXXXX" --json
```

判断结果：
- **成功**：返回包含文章正文的 JSON → 直接用于生成笔记，跳过后续步骤
- **失败**：返回 `Failed to fetch url` 或内容为空/登录页 → 进入第二步 CDP 模式

### 第二步（降级）：启动 CDP 并打开文章

```bash
# 确保 CDP proxy 运行
bash ~/.claude/skills/web-access/scripts/check-deps.sh

# 在后台标签页打开文章（替换 URL）
curl -s "http://localhost:3456/new?url=https://x.com/HiTw93/article/2048230976447557787"
# 返回 {"targetId":"XXXX"}，记录 targetId
```

### 第三步：等待页面渲染并提取内容

X 是 SPA，需要等待 React 渲染完成：

```bash
TARGET="上一步返回的 targetId"

# 等待页面加载（X 的 SPA 需要 3-5 秒）
sleep 5

# 检查页面状态
curl -s "http://localhost:3456/info?target=$TARGET"
# 确认 ready: "interactive" 或 "complete"

# 提取文章全文
curl -s -X POST "http://localhost:3456/eval?target=$TARGET" -d "
(function(){
  let el = document.querySelector('[data-testid=\"primaryColumn\"]') || document.querySelector('main');
  if(!el) return 'NO_CONTENT';
  return el.innerText;
})()
"
```

### 第四步：处理长文章（分段提取）

X 文章可能很长（超 8000 字），需要滚动 + 分段提取：

```bash
# 先滚到底部确保内容全部加载
curl -s "http://localhost:3456/scroll?target=$TARGET&direction=down&y=10000"
sleep 2

# 滚回顶部再提取
curl -s "http://localhost:3456/scroll?target=$TARGET&direction=up&y=10000"
sleep 1

# 提取完整内容（最多 16000 字符）
curl -s -X POST "http://localhost:3456/eval?target=$TARGET" -d "
(function(){
  let el = document.querySelector('[data-testid=\"primaryColumn\"]') || document.querySelector('main');
  if(!el) return 'NO_CONTENT';
  return el.innerText.substring(0, 16000);
})()
"
```

如果文章超过 16000 字符，可以分段提取：

```bash
# 第二段（从 16000 开始）
curl -s -X POST "http://localhost:3456/eval?target=$TARGET" -d "
(function(){
  let el = document.querySelector('[data-testid=\"primaryColumn\"]') || document.querySelector('main');
  if(!el) return 'NO_CONTENT';
  let text = el.innerText;
  return text.length > 16000 ? text.substring(16000, 32000) : '';
})()
"
```

### 第五步：关闭标签页

内容提取完毕后关闭标签页，保持浏览器整洁：

```bash
curl -s "http://localhost:3456/close?target=$TARGET"
```

## 提取内容格式说明

从 `innerText` 提取的内容包含：
- 文章标题（第一行）
- 作者信息（用户名、@handle、发布日期）
- 互动数据（Subscribe、转发、点赞等）— 可忽略
- 完整正文（所有段落、代码块、列表）
- 文末作者简介

需要在创建笔记时清理头部互动数据和尾部作者简介。

## CDP 前置条件

CDP 浏览器模式依赖用户 Chrome 的远程调试：

```bash
# 检查 CDP 是否可用
bash ~/.claude/skills/web-access/scripts/check-deps.sh
```

若返回连接超时，引导用户：
1. Chrome 地址栏打开 `chrome://inspect/#remote-debugging`
2. 勾选 **"Allow remote debugging for this browser instance"**
3. 可能需要重启 Chrome

## 快速判断

| 链接格式 | 操作 |
|---------|------|
| `x.com/*/article/*` | 先试 `tvly extract`，失败再 CDP（本 skill） |
| `x.com/*/status/*`（普通推文） | 先试 `tvly extract`，失败再 CDP |
| `x.com` 首页/列表页 | CDP 浏览器模式 |
