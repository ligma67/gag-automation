from playwright.sync_api import sync_playwright, Page, expect
import random
import requests
import json

count = 0

def block_css(route):
    if route.request.resource_type in ["image", "stylesheet", "media", "png"]:
        route.abort()
    else:
        route.continue_()
images = []

def login_into_roblox(page: Page, username, password):
    print("[1/4] Вход в аккаунт роблокс")
    page.goto("https://www.roblox.com/Login")
    page.locator("#login-username").fill(username)
    page.locator("#login-password").fill(password)
    page.locator("#login-button").click()
     # Don't wait for an exact URL — wait until we LEAVE the login page
    try:
        page.wait_for_url("**/home", timeout=15000)
    except:
        # If it didn't go to /home, log where it ended up
        print(f"    Текущий URL после логина: {page.url}")
        # Try to proceed anyway
        page.wait_for_url("**/home", timeout=30000)
    print("[1/4] Успех.")
def login_gag(page: Page):
    print("[2/4] Вход в gag.gg (надеюсь не пофиксят)")
    page.goto("https://gag.gg/vote/")
    if page.locator("#ez-accept-all").is_visible():
        page.locator("#ez-accept-all").click()
    page.locator(".rbxauth__signin").click()

    page.wait_for_url("**authorize.roblox.com**")
    page.get_by_role("button", name="Continue").click()
    button = page.get_by_test_id("permission-request-action-confirm")
    expect(button).to_be_enabled()
    button.click()
    page.wait_for_url("**gag.gg**")
    page.wait_for_timeout(3000)
    page.reload(wait_until="load")
    print("вход выполнен")

def vote_gag(page:Page):
    global count
    print("[3/4] Голосование (не накрутка и не бот)")
    page.route("**/*", block_css)
    page.goto("https://gag.gg/vote/", wait_until="load")
    swipe_div = page.locator("div.swipe__main")
    swp_button_like = page.locator(".swipe__btn--like")
    swp_button_dislike = page.locator(".swipe__btn--nope")
    page.wait_for_timeout(1500)
    if page.locator("#ez-accept-all").is_visible():
        page.locator("#ez-accept-all").click()
    if page.get_by_text("That's all for now!").is_visible():
        print("все испоьзовано")
    else:
        swipe_div.wait_for(state="visible", timeout=30000)
        while swipe_div.is_visible():
            rand = random.randint(0, 1)
            image = page.locator("img[loading='eager'].swipe__img").get_attribute("src")
            images.append(image)
            print(images)
            if page.get_by_text("That's all for now!").is_visible():
                print("попытки - все")
                break
            try:
                if rand == 1:
                    if swp_button_like.is_enabled():
                        swp_button_like.click(timeout=1000, force=True)
                else:
                    if swp_button_dislike.is_enabled():
                        swp_button_dislike.click(timeout=1000, force=True)
            except Exception:
                print("чет не так(")
                break
            page.wait_for_timeout(400)
            if page.locator(".swipe-jackpot").is_visible():
                count += 1
                print(f"СЕМЯ ПОЛУЧЕНО!!!! Всего за сессию: {count}")
                
                page.locator(".swipe-jackpot__btn").click()
        print("попытки закончились")
def delete_account(page:Page):
    print("[4/4] Удаление аккаунта")
    page.goto("https://gag.gg/profile/")
    page.get_by_text("🗑️ Delete account & data ▾").click()
    print("раскрыто dead")
    def safe_dialog_accept(dialog):
        try:
            dialog.accept()
        except Exception:
            # Если окно уже закрыто, просто молча пропускаем ошибку
            pass
    page.on("dialog", safe_dialog_accept)
    page.get_by_role("button", name="Delete my data").click()
    print("нажат удалить")
    page.wait_for_url("https://gag.gg/?deleted=1")
    page.wait_for_timeout(4000)
    print("Аккаунт удален (вроде)")
    
def main():
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    USERNAME = config["ROBLOX_USERNAME"]
    PASSWORD = config["ROBLOX_PASSWORD"]
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, )
        page = browser.new_page()
        login_into_roblox(page, USERNAME, PASSWORD)
        while True:
            login_gag(page)
            vote_gag(page)
            delete_account(page)
        browser.close()

if __name__ == "__main__":
    main()