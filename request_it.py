from playwright.sync_api import sync_playwright, Page, Route, expect
import random
import json

count = 0
images = []
def block_css(route):
    if route.request.resource_type in ["image", "stylesheet", "media", "png"]:
        route.abort()
    else:
        route.continue_()
def intercept_and_patch_js(route):
    try:
        # Скачиваем оригинальный файл с сервера
        response = route.fetch()
        js_code = response.text()
        
        print("[⚙️] Сетевой перехватчик: Модифицируем SwipeDeck скрипт...")
           
        # Тюнинг 1: Убираем задержку анимации (с 320мс до 0)
        js_code = js_code.replace("de=v?0:320", "de=0")
                
        # Тюнинг 2: Ускоряем появление джекпота (с 1100мс до 50мс)
        js_code = js_code.replace("yt=1100", "yt=50")
                
        # Тюнинг 3: Прокидываем функцию U во внешнюю область видимости (window)
        js_code = js_code.replace('_e.addEventListener("click"', 'window.botSwipe=U;_e.addEventListener("click"')
                
        # Отдаем браузеру прокачанную версию
        route.fulfill(
            response=response,
            content_type="application/javascript",
            body=js_code
        )
    except Exception as e:
        print(f"[❌] Ошибка модификации JS: {e}")
        route.continue_()
def login_into_roblox(page: Page, username, password):
    print("[1/4] Вход в аккаунт роблокс")
    page.goto("https://www.roblox.com/Login")
    page.locator("#login-username").fill(username)
    page.locator("#login-password").fill(password)
    page.locator("#login-button").click()
    try:
        page.wait_for_url("**/home", timeout=15000)
    except:
        print(f"    Текущий URL после логина: {page.url}")
        page.wait_for_url("**/home", timeout=30000)
    print("[1/4] Успех.")

def login_gag(page: Page):
    print("[2/4] Вход в gag.gg (надеюсь не пофиксят)")
    page.goto("https://gag.gg/")
    page.wait_for_timeout(555)
    if page.locator("#ez-accept-all").is_visible():
        page.locator("#ez-accept-all").click()
    try:
        page.locator(".rbxauth__signin").click(timeout=4000)

        page.wait_for_url("**authorize.roblox.com**")
        page.get_by_role("button", name="Continue").click()

            # 1. Ждем кнопку
        button = page.get_by_test_id("permission-request-action-confirm")
        
        # Это самое важное: скрипт будет ждать, пока кнопка станет активной (уберется disabled)
        expect(button).to_be_enabled(timeout=10000)
        
        print("[3/4] Кнопка стала активной, нажимаем...")
        button.click() 

        # 2. Не ждем лоадер редиректа Роблокса, а ждем появления Гага
        # Мы используем wait_for_url с паттерном, чтобы поймать момент возврата
        print("[⏳] Ожидаем редирект на gag.gg...")
        page.wait_for_url("https://gag.gg/?signed_in=1")
        # 3. Финальный релоад (твоя рабочая фишка)
        # Иногда после возврата сессия еще не "прогрелась", релоад её закрепляет
        page.wait_for_timeout(2000)
        page.goto("https://gag.gg/vote/**", wait_until="domcontentloaded", timeout=15000)
        print("вход выполнен")
        return 0
    except Exception:
        print("Что-то пошло не так... Возможно, аккаунт не был удален(")
        delete_account_via_ui_fast(page)
        return 1

def vote_gag(page: Page):
    global count
    print("[3/4] Голосование (модифицированный сверхбыстрый поток)")
    
    # Больше никакого page.route() здесь нет, чтобы не забивать память!
    page.goto("https://gag.gg/vote/", wait_until="domcontentloaded")
    if not page.locator(".rbxauth__signin").is_visible():
        print("профиль загрузился (вроде)")
    else:
        print("все плохо (вроде)")
    swipe_div = page.locator("div.swipe__main")
    
    page.wait_for_timeout(1500)
    if page.locator("#ez-accept-all").is_visible():
        page.locator("#ez-accept-all").click()
        
    if page.get_by_text("That's all for now!").is_visible():
        print("все использовано")
        return

    swipe_div.wait_for(state="visible", timeout=30000)
    
    while swipe_div.is_visible():
        if page.get_by_text("That's all for now!").is_visible():
            print("попытки - все")
            break
            
        # Логируем картинку (раз уж тебе это нужно)
        try:
            image = page.locator("img.swipe__img").first.get_attribute("src")
            if image and image not in images:
                images.append(image)
        except Exception:
            pass
            
        rand = random.randint(0, 1)
        action = "like" if rand == 1 else "dislike"
        
        try:
            # 🔥 МАГИЯ: Дергаем внутреннюю функцию свайпа напрямую из JS сайта!
            page.evaluate(f"window.botSwipe('{action}')")
        except Exception:
            # Фолбэк на обычные клики, если вдруг JS не подменился
            try:
                if action == "like":
                    page.locator(".swipe__btn--like").click(timeout=500, force=True)
                else:
                    page.locator(".swipe__btn--nope").click(timeout=500, force=True)
            except Exception:
                print("чет не так(")
                break
                
        # Так как мы вырезали анимации карт, задержку между свайпами можно 
        # смело снизить с 400мс до 120-150мс (чисто чтобы сервер не забанил за DDOS)
        page.wait_for_timeout(130)
        
        # Проверяем джекпот
            # 🔥 ФИКС: Проверяем видимость САМОЙ кнопки, а не контейнера
        if page.locator(".swipe-jackpot__btn").is_visible():
            count += 1
            print(f"СЕМЯ ПОЛУЧЕНО!!!! Всего за сессию: {count}")
                
            try:
                # Добавляем быстрый timeout=1000 (1 секунда), чтобы робот никогда не вис намертво
                page.locator(".swipe-jackpot__btn").click(timeout=1000, force=True)
                page.wait_for_timeout(500)
            except Exception as e:
                print(f"[!] Не удалось кликнуть на кнопку джекпота: {e}")

            
    print("попытки закончились")
def delete_account_with_fetch(page: Page):
    print("[4/4] Молниеносное удаление аккаунта через API...")
    
    try:
        # Отправляем запрос на удаление от лица браузера
        success = page.evaluate("""
            async () => {
                try {
                    const response = await fetch("https://gag.gg/api/account/delete", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        }
                    });
                    return response.ok;
                } catch (e) {
                    return false;
                }
            }
        """)
        
        if success:
            print("Успех: Аккаунт удален через API!")
            
            # 🔥 ФИКС: Удаляем куки ТОЛЬКО для сайта gag.gg
            # Сессия roblox.com при этом остается нетронутой!
            page.context.clear_cookies(domain="gag.gg")
            print("Куки gag.gg очищены. Сессия Roblox сохранена.")
            
        else:
            print("[!] API вернул ошибку, возможно сессия уже истекла или требуется тело запроса.")
            # На всякий случай чистим куки сайта и при ошибке
            page.context.clear_cookies(domain="gag.gg")
            
    except Exception as e:
        print(f"[❌] Не удалось отправить API запрос: {e}")
    
    # Небольшая пауза для серверов gag.gg
    page.wait_for_timeout(1500)

def delete_account_via_ui_fast(page: Page): 
    print("[4/4] Удаление ...")
    try:
        # 1. Просто заходим на страницу
        page.unroute_all() 
        page.goto("https://gag.gg/profile/", timeout=10000)
        page.wait_for_load_state("domcontentloaded")
        delete_button = page.get_by_text("🗑️ Delete account & data ▾")
        delete_button.wait_for(state="visible", timeout=15000)
        delete_button.click()  
        # expand dropdown
        page.once("dialog", lambda dialog: dialog.accept())
        del_btn = page.get_by_role("button", name="Delete my data")
        del_btn.wait_for(state="visible", timeout=10000)  # <-- wait
        print('sohwing button')
        page.wait_for_timeout(2000)
        del_btn.click()
        # 4. Ждем завершения
        page.wait_for_url("https://gag.gg/?deleted=1", timeout=10000)
        print("удаление куки на всякий()")
        page.context.clear_cookies(domain="gag.gg")
        page.locator(".rbxauth__signin").wait_for(state="visible", timeout=5000)
        print("Успех: Аккаунт удален!")
        
    except Exception as e:
        print(f"[!] Ошибка удаления: {e}")
    finally:
        page.route("**/*", block_css)
        page.route("**/_astro/SwipeDeck*.js", intercept_and_patch_js)

    
def main():
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    USERNAME = config["ROBLOX_USERNAME"]
    PASSWORD = config["ROBLOX_PASSWORD"]

    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        
        # ==========================================
        # 🔥 ЕДИНАЯ НАСТРОЙКА СЕТИ (ПРАВИЛА ОВЕРРАЙДА)
        # ==========================================
        
        # 1. Твой блокировщик картинок и стилей
        
                
        # 2. Наш инжектор кода в оригинальный скрипт сайта
        

        # Важно: в Playwright последнее зарегистрированное правило имеет приоритет.
        # Поэтому сначала регистрируем общий блок картинок, а затем — точечную подмену JS.
        
        
        # ==========================================
        
        login_into_roblox(page, USERNAME, PASSWORD)
        page.route("**/*", block_css)
        page.route("**/_astro/SwipeDeck*.js", intercept_and_patch_js)
        while True:
            if login_gag(page) == 0:
                vote_gag(page)
                delete_account_via_ui_fast(page)
            
            
            
        browser.close()

if __name__ == "__main__":
    main()