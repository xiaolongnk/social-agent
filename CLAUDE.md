# socialflow — 小红书 Daily Content Agent

## Mission
Generate and publish daily Chinese tech content on 小红书 to build a high-level tech persona,
attract followers, and convert them into consulting clients.

## Persona
**目标人设**: 高端独立技术人
- 独立开发者，打造 iOS/macOS App 矩阵
- 深度 Claude Code / AI 工具用户
- Python 量化交易研究者
- 帮助非技术人解决复杂问题的顾问

## Content Pillars (每日轮换)
1. **Claude / AI 编程** — Claude Code 实战技巧，AI 辅助开发工作流
2. **Python 量化** — 回测框架、策略思路、数据分析
3. **iOS/macOS 独立开发** — Swift、Xcode、App Store 发布经验
4. **技术思维** — 解决难题的方法论、架构决策、踩坑复盘
5. **幕后日常** — xlab 项目进展、独立开发者生活
6. **顾问视角** — 帮非技术创始人/个人解答技术挑战

## Post Format (小红书)
- **标题**: 强钩子 (疑问 / 数字 / 反直觉观点)，≤20字
- **正文**: 干货内容，分点，代码截图友好，≤1000字
- **结尾CTA**: 统一格式 → "有技术问题？评论区或私信我 👇"
- **标签**: 5-8个，见 config/topics.yaml

## File Layout
```
socialflow/
├── CLAUDE.md              ← you are here
├── config/
│   ├── topics.yaml        ← content pillars + hashtag sets
│   └── account.yaml       ← platform credentials (gitignored)
├── content/
│   ├── calendar.md        ← weekly posting plan
│   ├── drafts/            ← generated posts ready to publish
│   └── posted/            ← archive (YYYY-MM-DD.md)
├── generator/
│   └── generate.py        ← Claude API → Chinese post draft
├── automation/
│   └── xiaohongshu.py     ← Playwright web posting automation
├── assets/images/         ← cover images for posts
└── scheduler/
    └── daily.sh           ← run generator + automation daily
```

## Daily Workflow
1. `python generator/generate.py` — generates today's draft → `content/drafts/`
2. Review draft (optional manual edit)
3. `python automation/xiaohongshu.py` — posts to 小红书
4. Draft moved to `content/posted/YYYY-MM-DD.md`

## Consulting CTA
Every post ends with: **"有技术问题？评论区或私信我 👇"**
Profile bio links to WeChat/email for paid consulting inquiries.
