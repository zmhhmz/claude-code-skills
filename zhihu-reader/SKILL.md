---
name: zhihu-reader
description: |
  读取知乎文章内容。当用户分享 zhihu.com 或 zhuanlan.zhihu.com 链接时触发。
  知乎反爬严格，所有非浏览器工具均被拦截，本 skill 通过搜索镜像源获取完整内容。
allowed-tools: Bash(tvly *), Agent
---

# Zhihu Reader

知乎（zhihu.com / zhuanlan.zhihu.com）反爬严格，以下工具**全部失败**（已验证 2026-04-28）：
- Tavily extract → `Failed to fetch url`
- webReader / mcp__web_reader__webReader → 只拿到 SEO 预渲染的截断内容
- curl（任何 User-Agent）→ 584 字节反爬挑战页
- Zhihu API（/api/posts/）→ 404 或参数异常

**不要浪费时间尝试直接提取知乎链接。**

## 工作流程

### 第一步：搜索镜像源

用文章标题或关键内容在搜索引擎找转载/镜像：

```bash
# 从 URL 获取文章标题（SEO 预渲染通常包含标题）
tvly extract "https://zhuanlan.zhihu.com/p/XXXXX" --json --timeout 15

# 用标题搜索镜像源
tvly search "文章标题 site:mp.weixin.qq.com OR site:inews.qq.com OR site:cnblogs.com OR site:sina.com.cn" --json --max-results 5
```

### 第二步：从镜像源提取内容

常见可提取的转载平台：
- **腾讯新闻** (view.inews.qq.com) — 成功率最高，内容完整
- **博客园** (cnblogs.com) — 技术文章常见
- **新浪科技** (finance.sina.com.cn)
- **微信公众号** (mp.weixin.qq.com)

```bash
tvly extract "镜像URL" --json --extract-depth advanced --timeout 30
```

### 第三步（备选）：CDP 浏览器

若镜像源不可用且需完整原文，使用 web-access skill 的 CDP 模式：
1. 用户需先在 Chrome 打开 `chrome://inspect/#remote-debugging` 并勾选允许远程调试
2. 参考 web-access skill 文档操作

## 快速判断

| 情况 | 操作 |
|------|------|
| 知乎文章链接 | 直接搜镜像，不尝试提取 |
| 知乎问答页 | 同上，搜镜像 |
| 知乎专栏首页 | CDP 处理 |
