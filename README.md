# 🔥 热点趋势汇总 · AI Hot Topics

**AI 热点每小时更新，找选题不用刷一天。**
**AI hot topics, updated hourly — find your next story in one page, not one day of scrolling.**

[![Live](https://img.shields.io/badge/Live-每小时更新-brightgreen)](https://gicp.fun/s/fdjak4/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-在线预览-blue)](https://jim131431.github.io/ai-hot-topics/)
[![Content](https://img.shields.io/badge/Content-66%20%2F%2024%20%2F%2018-orange)](#-亮点--highlights)

## 🌐 在线访问 · Live

| 入口 | 链接 |
|---|---|
| 🇨🇳 国内站（每小时更新，国内直开） | https://gicp.fun/s/fdjak4/ |
| 🌍 GitHub Pages | https://jim131431.github.io/ai-hot-topics/ |
| 💻 源码仓库 | https://github.com/jim131431/ai-hot-topics |

> 收藏起来每天打开看，找 AI 选题不用刷一天。
> Bookmark it and check daily — one page replaces a day of feed-scrolling.

## ✨ 亮点 · Highlights

- 📰 **66 条 AI 新闻** — 每小时刷新，紧跟 X 上最热的 AI 话题
  *66 AI stories, refreshed hourly from the hottest AI topics on X*
- 👥 **24 条人物动态** — AI 圈关键人物在说什么，一眼看完
  *24 figure updates — what key people in AI are saying*
- 🎬 **18 条测评视频** — 自制中文配音 + 烧录字幕，页内点开就播
  *18 review videos with Chinese voiceover & subtitles, playable in-page*
- 🏆 **AI 模型评分** — 只收录有来源的分数，不估分、不灌水
  *Model scores with sources only — no made-up numbers*
- 🗂️ **6 个栏目** — 为你推荐 / AI频道 / AI发展趋势 / 人物动态 / 测评视频 / AI评分，各栏独立不串栏
  *6 columns: For You / AI Channel / AI Trends / Figures / Reviews / Scores*
- 🔥 **今日必看 Top 3** — 打开先看这三条，再决定深挖哪条
  *Today's Top 3 picks right at the top*
- 📱 **手机友好** — 移动端底部导航、深色模式、搜索、爆款/收藏筛选
  *Mobile-first: bottom nav, dark mode, search, filters*
- ↗️ **一键分享** — 分享给朋友 / 复制链接 / 每条卡片可转发
  *One-tap share, copy link, per-card forwarding*
- 👁️ **浏览量永不重置** — 只累加，同一浏览器同一天刷新不重复计数
  *View count only accumulates, never resets*

## 🚀 快速开始 · Quick Start

直接打开在线站，或本地运行：

```bash
git clone https://github.com/jim131431/ai-hot-topics.git
cd ai-hot-topics
# 直接用浏览器打开 index.html，或起一个本地服务
python3 -m http.server 8000
# 访问 http://localhost:8000
```

重新构建（内容更新后）：

```bash
python3 build.py
```

构建会校验锁定规则：文章 ≥66、人物动态 ≥24、测评视频 ≥18、6 栏完整、小缩略图、浏览量统计等，任一不满足即报错，绝不悄悄缩量。

## 🗂️ 项目结构 · Structure

```
ai-hot-topics/
├── index.html       # 当前生成的单页站点（可直接打开）
├── template.html    # 页面模板（版式唯一来源）
├── build.py         # 构建脚本：读 content.json 生成站点 + 断言校验
├── content.json     # 本轮内容数据（items / figures / reviews / scores）
└── README.md        # 本文件
```

## 📌 说明 · Notes

- 测评视频均为自制内容（中文女声配音 + 字幕），不搬运他人原视频。
  *All review videos are original productions, not reposts.*
- 内容聚焦 AI：不发与 AI 无关的新闻，政治话题只收 AI 相关。
  *AI-only content; politics only when AI-related.*
- 每小时自动更新并同步到国内站，国内无需任何工具即可打开。
  *Updated hourly and synced to the domestic mirror.*

## ⭐ 支持一下 · Star

觉得有用，点个 **Star** ⭐ 支持一下，让更多找 AI 选题的人看到它。
也欢迎分享给做 AI 内容的朋友：https://gicp.fun/s/fdjak4/

*If this saves you scrolling time, give it a Star ⭐ and share it with a friend who covers AI.*
