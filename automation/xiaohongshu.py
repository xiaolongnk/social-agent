#!/usr/bin/env python3
"""
小红书 web automation via Playwright.
Reads today's draft from content/drafts/YYYY-MM-DD.md and publishes it.

First-time setup:
  1. Run with --login flag to open browser and log in manually
  2. Session cookies are saved to ~/.socialflow/xhs_cookies.json
  3. Future runs reuse the saved session

Usage:
  python automation/xiaohongshu.py              # post today's draft
  python automation/xiaohongshu.py --login      # interactive login + save session
  python automation/xiaohongshu.py --dry-run    # parse draft but don't post
  python automation/xiaohongshu.py --file content/drafts/2026-03-23.md
"""

import argparse
import datetime
import json
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

ROOT = Path(__file__).parent.parent
DRAFTS_DIR = ROOT / "content" / "drafts"
POSTED_DIR = ROOT / "content" / "posted"
POSTED_DIR.mkdir(parents=True, exist_ok=True)

COOKIES_PATH = Path.home() / ".socialflow" / "xhs_cookies.json"
COOKIES_PATH.parent.mkdir(parents=True, exist_ok=True)

XHS_URL = "https://www.xiaohongshu.com"
XHS_CREATE_URL = "https://creator.xiaohongshu.com/publish/publish"


def parse_draft(path: Path) -> dict:
    """Parse markdown draft into title, body, hashtags."""
    text = path.read_text(encoding="utf-8")

    # Strip frontmatter
    if text.startswith("---"):
        parts = text.split("---", 2)
        text = parts[2].strip() if len(parts) >= 3 else text

    # Extract title
    title_match = re.search(r"【标题】\s*(.+)", text)
    title = title_match.group(1).strip() if title_match else ""

    # Extract body
    body_match = re.search(r"【正文】\s*([\s\S]+?)(?=【结尾】|【标签】|$)", text)
    body = body_match.group(1).strip() if body_match else ""

    # Extract ending CTA
    ending_match = re.search(r"【结尾】\s*([\s\S]+?)(?=【标签】|$)", text)
    ending = ending_match.group(1).strip() if ending_match else "有技术问题？评论区或私信我 👇"

    # Extract hashtags
    tags_match = re.search(r"【标签】\s*([\s\S]+?)$", text)
    tags = tags_match.group(1).strip() if tags_match else ""

    full_content = f"{body}\n\n{ending}\n\n{tags}"

    return {
        "title": title,
        "content": full_content,
        "tags": tags,
    }


def save_cookies(context) -> None:
    cookies = context.cookies()
    COOKIES_PATH.write_text(json.dumps(cookies, ensure_ascii=False, indent=2))
    print(f"Session saved: {COOKIES_PATH}")


def load_cookies(context) -> bool:
    if not COOKIES_PATH.exists():
        return False
    cookies = json.loads(COOKIES_PATH.read_text())
    context.add_cookies(cookies)
    print(f"Session loaded: {COOKIES_PATH}")
    return True


def login_flow(playwright) -> None:
    """Open browser for manual login, then save session."""
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto(XHS_URL)
    print("\nLog in to 小红书 in the browser window.")
    print("After you are fully logged in, press Enter here to save the session...")
    input()
    save_cookies(context)
    browser.close()
    print("Login session saved. Run without --login to post.")


def post_draft(playwright, draft: dict, dry_run: bool = False) -> bool:
    """Post a draft to 小红书 creator studio."""
    if dry_run:
        print("\n[DRY RUN] Would post:")
        print(f"  Title:   {draft['title']}")
        print(f"  Content: {draft['content'][:100]}...")
        return True

    browser = playwright.chromium.launch(headless=False)  # headless=True once stable
    context = browser.new_context()

    if not load_cookies(context):
        print("No saved session. Run with --login first.")
        browser.close()
        return False

    page = context.new_page()

    try:
        page.goto(XHS_CREATE_URL, timeout=30000)
        time.sleep(3)

        # Select "text post" tab if available
        try:
            text_tab = page.locator("text=文字").first
            text_tab.click()
            time.sleep(1)
        except Exception:
            pass

        # Enter title
        title_input = page.locator("input[placeholder*='标题']").first
        title_input.click()
        title_input.fill(draft["title"])
        time.sleep(1)

        # Enter content
        content_area = page.locator("div[contenteditable='true']").first
        content_area.click()
        content_area.fill(draft["content"])
        time.sleep(2)

        # Click publish
        publish_btn = page.locator("button:has-text('发布')").first
        publish_btn.click()
        time.sleep(3)

        print("Post published successfully.")
        save_cookies(context)  # refresh session
        return True

    except PlaywrightTimeout as e:
        print(f"Timeout during posting: {e}")
        page.screenshot(path="automation/last_error.png")
        return False
    except Exception as e:
        print(f"Error during posting: {e}")
        page.screenshot(path="automation/last_error.png")
        return False
    finally:
        browser.close()


def mark_posted(draft_path: Path) -> None:
    today = datetime.date.today().isoformat()
    posted_path = POSTED_DIR / draft_path.name
    content = draft_path.read_text(encoding="utf-8")
    # Update status in frontmatter
    content = content.replace("status: draft", f"status: posted\nposted_at: {today}")
    posted_path.write_text(content, encoding="utf-8")
    draft_path.unlink()
    print(f"Moved to posted: {posted_path}")


def main():
    parser = argparse.ArgumentParser(description="Post to 小红书")
    parser.add_argument("--login", action="store_true", help="Interactive login to save session")
    parser.add_argument("--dry-run", action="store_true", help="Parse and preview without posting")
    parser.add_argument("--file", type=str, help="Specific draft file to post")
    args = parser.parse_args()

    with sync_playwright() as playwright:
        if args.login:
            login_flow(playwright)
            return

        # Find draft
        if args.file:
            draft_path = Path(args.file)
        else:
            today = datetime.date.today().isoformat()
            draft_path = DRAFTS_DIR / f"{today}.md"

        if not draft_path.exists():
            print(f"No draft found: {draft_path}")
            print("Run: python generator/generate.py")
            sys.exit(1)

        draft = parse_draft(draft_path)
        print(f"Draft: {draft_path.name}")
        print(f"Title: {draft['title']}")

        success = post_draft(playwright, draft, dry_run=args.dry_run)

        if success and not args.dry_run:
            mark_posted(draft_path)


if __name__ == "__main__":
    main()
