#!/usr/bin/env python3
"""
Reusable Bilibili Creator Center uploader for ai-explainer-video skill.
Uses an isolated Playwright Chrome profile (~/.copilot/bili-profile) — never reads personal browser cookies.
Defaults to headless mode when already signed in; falls back to visible window if QR login is needed.
"""
import argparse
import asyncio
import json
import os
import sys
import time
from playwright.async_api import async_playwright

CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE_DIR = os.path.expanduser("~/.copilot/bili-profile")


async def run_upload(args, headless: bool):
    os.makedirs(PROFILE_DIR, mode=0o700, exist_ok=True)
    os.chmod(PROFILE_DIR, 0o700)

    captured = {"bvid": None, "aid": None, "need_visible_login": False, "api": None}

    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            executable_path=CHROME_PATH,
            headless=headless,
            viewport={"width": 1380, "height": 940},
            args=["--disable-blink-features=AutomationControlled"]
        )
        page = ctx.pages[0] if ctx.pages else await ctx.new_page()

        async def on_response(resp):
            url = resp.url
            if "data.bilibili.com/log" in url or "multipart/part" in url:
                return
            if resp.request.method == "POST" and "member.bilibili.com" in url:
                try:
                    body = await resp.json()
                    if "/x/vu/web/add" in url or "/x/vu/web/cover/up" in url:
                        print(f"[POST] {resp.status} {url.split('?')[0]} -> {json.dumps(body, ensure_ascii=False)[:240]}", flush=True)
                    data = body.get("data")
                    if isinstance(data, dict) and body.get("code") == 0 and data.get("bvid"):
                        captured["bvid"] = data["bvid"]
                        captured["aid"] = data.get("aid")
                        captured["api"] = body
                except Exception:
                    pass

        page.on("response", on_response)

        if not headless:
            await page.bring_to_front()
        await page.goto("https://member.bilibili.com/platform/upload/video/frame", wait_until="domcontentloaded")
        await asyncio.sleep(3.0)

        # Check login cookie (SESSDATA)
        cookies = await ctx.cookies(["https://www.bilibili.com", "https://member.bilibili.com"])
        has_sess = any(c["name"] == "SESSDATA" and c.get("value") for c in cookies)
        if not has_sess:
            if headless:
                print("LOGIN_REQUIRED: Session expired in headless mode; switching to visible Chrome for QR scan.", flush=True)
                captured["need_visible_login"] = True
                await ctx.close()
                return captured
            print("WAITING_FOR_QR_LOGIN: Please scan the Bilibili QR code in the Chrome window!", flush=True)
            t0 = time.time()
            while time.time() - t0 < 300:
                cookies = await ctx.cookies(["https://www.bilibili.com", "https://member.bilibili.com"])
                if any(c["name"] == "SESSDATA" and c.get("value") for c in cookies):
                    print("[OK] QR login succeeded!", flush=True)
                    if "member.bilibili.com/platform/upload/video" not in page.url:
                        await page.goto("https://member.bilibili.com/platform/upload/video/frame", wait_until="domcontentloaded")
                    await asyncio.sleep(2.5)
                    break
                await asyncio.sleep(1.5)
            else:
                await ctx.close()
                raise RuntimeError("Timed out waiting for Bilibili QR login.")

        # Step 1: Select MP4 file
        file_loc = page.locator('input[type="file"][accept*=".mp4"]').first
        await file_loc.wait_for(state="attached", timeout=25000)
        print(f"Uploading video: {args.video}", flush=True)
        await file_loc.set_input_files(args.video)

        title_loc = page.locator('input[placeholder="请输入稿件标题"]').first
        await title_loc.wait_for(state="visible", timeout=30000)
        await asyncio.sleep(1.2)

        # Dismiss tutorial popup if present
        know = page.locator('button:has-text("知道了")')
        if await know.count() > 0 and await know.first.is_visible():
            await know.first.click()
            await asyncio.sleep(0.4)

        # Step 2: Title
        await title_loc.click()
        await title_loc.fill("")
        await title_loc.fill(args.title)
        print(f"[OK] Title: {args.title}", flush=True)
        await asyncio.sleep(0.8)

        # Step 3: 创作声明 (default: 含AI生成内容)
        decl = page.locator('input[placeholder*="创作声明"]').first
        if await decl.count() > 0 and await decl.is_visible():
            await decl.scroll_into_view_if_needed()
            await decl.click()
            await asyncio.sleep(0.5)
            opt = page.locator(f'li.bcc-option:has-text("{args.declaration}")').first
            if await opt.count() > 0 and await opt.is_visible():
                await opt.click()
                print(f"[OK] 创作声明: {args.declaration}", flush=True)
            else:
                await page.keyboard.press("Escape")
            await asyncio.sleep(0.4)

        # Step 4: 分区 (default: 人工智能)
        sel_ctrl = page.locator('.select-controller').first
        if await sel_ctrl.count() > 0:
            await sel_ctrl.scroll_into_view_if_needed()
            if args.partition not in (await sel_ctrl.inner_text()):
                await sel_ctrl.click()
                await asyncio.sleep(0.6)
                cand = page.locator(f'.drop-list-v2-item:has-text("{args.partition}")').first
                if await cand.count() > 0 and await cand.is_visible():
                    await cand.click()
                    print(f"[OK] 分区: {args.partition}", flush=True)
                    await asyncio.sleep(0.5)

        # Step 5: Tags (clear auto-added MOD tag, insert user tags)
        mod_tag = page.locator('.label-item-v2-container:has-text("MOD")')
        if await mod_tag.count() > 0:
            close_el = mod_tag.first.locator('i, svg, .icon-close, [class*="close"]').first
            if await close_el.count() > 0:
                await close_el.click(force=True)
                await asyncio.sleep(0.3)

        tag_list = [t.strip() for t in args.tags.split(",") if t.strip()][:10]
        tag_input = page.locator('input[placeholder="按回车键Enter创建标签"]').first
        await tag_input.scroll_into_view_if_needed()
        existing = await page.evaluate("""() => [...document.querySelectorAll('.label-item-v2-container')].map(e => (e.innerText||'').trim().toLowerCase())""")
        for tg in tag_list:
            if tg.lower() in existing:
                continue
            await tag_input.click()
            await tag_input.fill(tg)
            await tag_input.press("Enter")
            await asyncio.sleep(0.22)
        print(f"[OK] Tags: {tag_list}", flush=True)

        # Step 6: Description
        if args.desc:
            desc_loc = page.locator('.ql-editor[data-placeholder*="填写更全面的相关信息"]').first
            await desc_loc.scroll_into_view_if_needed()
            await desc_loc.click()
            await desc_loc.fill(args.desc)
            print("[OK] Description filled", flush=True)

        # Step 7: Wait for upload 100% + auto-cover generation
        t_up = time.time()
        while time.time() - t_up < 240:
            txt = await page.evaluate("() => document.body.innerText")
            if "上传完成" in txt:
                print("[OK] Upload 100% complete!", flush=True)
                break
            await asyncio.sleep(1.5)
        await asyncio.sleep(4.5)

        # Step 8: Click 立即投稿
        if not args.dry_run:
            sub_btn = page.locator('span.submit-add:has-text("立即投稿")').first
            await sub_btn.scroll_into_view_if_needed()
            await asyncio.sleep(0.4)
            await sub_btn.click()
            print("[OK] Clicked 立即投稿! Waiting for /x/vu/web/add response...", flush=True)

            t_sub = time.time()
            while time.time() - t_sub < 60:
                if captured["bvid"]:
                    break
                await asyncio.sleep(1.2)

        await asyncio.sleep(1.5)
        await ctx.close()
        return captured


async def main():
    parser = argparse.ArgumentParser(description="Upload an MP4 to Bilibili Creator Center via Playwright")
    parser.add_argument("--video", required=True, help="Absolute path to MP4 file")
    parser.add_argument("--title", required=True, help="Bilibili video title")
    parser.add_argument("--desc", default="", help="Bilibili video description")
    parser.add_argument("--tags", required=True, help="Comma-separated tags (max 10)")
    parser.add_argument("--partition", default="人工智能", help="Bilibili category/分区 (default: 人工智能)")
    parser.add_argument("--declaration", default="含AI生成内容", help="创作声明 option (default: 含AI生成内容)")
    parser.add_argument("--visible", action="store_true", help="Force visible Chrome window instead of headless-first")
    parser.add_argument("--dry-run", action="store_true", help="Fill form and upload without clicking 立即投稿")
    parser.add_argument("--result-json", default="", help="Optional path to write JSON result")
    args = parser.parse_args()

    res = await run_upload(args, headless=not args.visible)
    if res.get("need_visible_login"):
        res = await run_upload(args, headless=False)

    if args.result_json:
        with open(args.result_json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"BILI_UPLOAD_RESULT={json.dumps(res, ensure_ascii=False)}", flush=True)
    if not args.dry_run and not res.get("bvid"):
        sys.exit(2)


if __name__ == "__main__":
    asyncio.run(main())
