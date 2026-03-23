#!/usr/bin/env python3
"""
Daily post generator for 小红书.
Uses Claude API to generate a Chinese tech post based on today's content pillar.
Output: content/drafts/YYYY-MM-DD.md
"""

import os
import sys
import yaml
import datetime
from pathlib import Path

import anthropic

ROOT = Path(__file__).parent.parent
CONFIG_DIR = ROOT / "config"
DRAFTS_DIR = ROOT / "content" / "drafts"
DRAFTS_DIR.mkdir(parents=True, exist_ok=True)


def load_topics() -> dict:
    with open(CONFIG_DIR / "topics.yaml") as f:
        return yaml.safe_load(f)


def get_todays_pillar(topics: dict) -> dict:
    """Rotate pillars by day of week (Mon=0 ... Sun=6)."""
    pillars = topics["pillars"]
    day = datetime.date.today().weekday()  # 0=Monday
    # rotation_day in yaml is 1-indexed (1=Monday); Sunday falls back to pillar 0
    for pillar in pillars:
        if pillar.get("rotation_day") == day + 1:
            return pillar
    return pillars[day % len(pillars)]


def generate_post(pillar: dict, custom_topic: str | None = None) -> str:
    client = anthropic.Anthropic()

    topic_hint = custom_topic or pillar["topic_ideas"][
        datetime.date.today().timetuple().tm_yday % len(pillar["topic_ideas"])
    ]
    hashtags = " ".join(pillar["hashtags"])

    system_prompt = """你是一位在小红书上分享技术干货的高端独立技术人。
你的人设：
- 独立 iOS/macOS App 开发者，同时维护多个上架产品
- 深度使用 Claude Code / AI 工具提升开发效率
- Python 量化交易研究者
- 为非技术人提供技术顾问服务

写作风格：
- 真实、有深度、不浮夸
- 有具体细节和数字，不说废话
- 分点清晰，适合手机阅读
- 语气自信但不说教
- 结尾固定加上：有技术问题？评论区或私信我 👇"""

    user_prompt = f"""今天的内容方向：{pillar['name']}
主题灵感：{topic_hint}

请写一篇小红书帖子，格式如下：

【标题】（强钩子，≤20字，吸引技术人或想了解技术的人）

【正文】
（300-600字干货内容，分点，有具体例子或数字）

【结尾】
有技术问题？评论区或私信我 👇

【标签】
{hashtags}

只输出帖子内容本身，不要加任何解释。"""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[{"role": "user", "content": user_prompt}],
        system=system_prompt,
    )

    return message.content[0].text


def save_draft(content: str, pillar: dict) -> Path:
    today = datetime.date.today().isoformat()
    draft_path = DRAFTS_DIR / f"{today}.md"

    draft = f"""---
date: {today}
pillar: {pillar['id']}
status: draft
---

{content}
"""
    draft_path.write_text(draft, encoding="utf-8")
    print(f"Draft saved: {draft_path}")
    return draft_path


def main():
    custom_topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else None

    topics = load_topics()
    pillar = get_todays_pillar(topics)
    print(f"Pillar: {pillar['name']}")
    if custom_topic:
        print(f"Custom topic: {custom_topic}")

    print("Generating post...")
    content = generate_post(pillar, custom_topic)
    draft_path = save_draft(content, pillar)

    print("\n--- Preview ---")
    print(content)
    print(f"\nDraft at: {draft_path}")


if __name__ == "__main__":
    main()
