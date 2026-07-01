import asyncio
from playwright.async_api import async_playwright, Page
import random
import json

total_seeds = 0

async def login_roblox(page, username, password, label):
    print(f"[{label}] [1/4] Roblox login")
    await page.goto("https://www.roblox.com/Login",
                    wait_until="domcontentloaded", timeout=30000)
    await page.locator("#login-username").fill(username)
    await page.locator("#login-password").fill(password)
    await page.locator("#login-button").click()

    try:
        await page.wait_for_url("**/home", timeout=25000)
    except Exception:
        print(f"[{label}]     URL: {page.url}")
        await page.wait_for_url("**/home", timeout=30000)
    print(f"[{label}] [1/4] OK")

async def login_gag(page, label):
    print(f"[{label}] [2/4] gag login")
    await page.goto("https://gag.gg/vote/",
                    wait_until="domcontentloaded", timeout=30000)

    try:
        btn = page.locator("#ez-accept-all")
        if await btn.is_visible(timeout=3000):
            await btn.click()
    except Exception:
        pass

    await page.locator(".rbxauth__signin").click()
    await page.wait_for_url("**authorize.roblox.com**", timeout=20000)
    await page.get_by_role("button", name="Continue").click()
    await page.get_by_test_id("permission-request-action-confirm").click()
    await page.wait_for_url("**gag.gg**", timeout=20000)
    await page.wait_for_timeout(2000)   
    await page.reload(wait_until="load")
    print(f"[{label}] [2/4] OK")

async def vote_gag(page, label):
    global total_seeds
    print(f"[{label}] [3/4] Voting")
    await page.goto("https://gag.gg/vote/",
                    wait_until="load", timeout=30000)

    await page.wait_for_timeout(1000)
    try:
        if await page.locator("#ez-accept-all").is_visible():
            await page.locator("#ez-accept-all").click()
    except Exception:
        pass

    if await page.get_by_text("That's all for now!").is_visible():
        print(f"[{label}]     no votes left")
        return

    swipe = page.locator("div.swipe__main")
    like = page.locator(".swipe__btn--like")
    dislike = page.locator(".swipe__btn--nope")

    await swipe.wait_for(state="visible", timeout=15000)

    while await swipe.is_visible():
        if await page.get_by_text("That's all for now!").is_visible():
            break
        try:
            btn = like if random.randint(0, 1) else dislike
            if await btn.is_enabled():
                await btn.click(timeout=1000, force=True)
        except Exception:
            break
        await page.wait_for_timeout(400)
        if await page.locator(".swipe-jackpot").is_visible():
            total_seeds += 1
            print(f"[{label}]     SEED #{total_seeds}")
            await page.locator(".swipe-jackpot__btn").click()

async def delete_account(page, label):
    print(f"[{label}] [4/4] Delete")
    page.once("dialog", lambda d: asyncio.ensure_future(d.accept()))
    await page.goto("https://gag.gg/profile/", timeout=20000)
    await page.get_by_text("🗑️ Delete account & data ▾").click()
    await page.get_by_role("button", name="Delete my data").click()
    await page.wait_for_url("https://gag.gg/?deleted=1", timeout=15000)
    await page.wait_for_timeout(2000)
    print(f"[{label}] [4/4] deleted")

async def run_account(page, acc, label):
    await login_roblox(page, acc["ROBLOX_USERNAME"], acc["ROBLOX_PASSWORD"], label)

    while True:
        try:
            await login_gag(page, label)
            await vote_gag(page, label)
            await delete_account(page, label)
        except Exception as e:
            print(f"[{label}] error: {e}, retry in 5s...")
            await asyncio.sleep(5)

async def main():
    with open("config3.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    accounts = config["accounts"]

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        for i, acc in enumerate(accounts):
            label = f"ACC{i}"
            print(f"\n{'='*40}\n[{label}] Starting: {acc['ROBLOX_USERNAME']}\n{'='*40}")
            try:
                await run_account(page, acc, label)
            except Exception as e:
                print(f"[{label}] FATAL: {e}")
            # After the infinite loop ends (it won't unless error),
            # move to next account. For true next-account logic:
            break  # remove this later — for now it runs first account only

        await browser.close()
        print(f"\nTotal seeds: {total_seeds}")

if __name__ == "__main__":
    asyncio.run(main())