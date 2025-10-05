from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from utils import processar_estatisticas, load_json, analisar_jogo
from functools import wraps
from pos import xpaths
import os, sys
import time


url = "https://www.sofascore.com/"


def retry(max_attempts=10, delay=2, exceptions=(Exception,)):
    """Decorator para retry automático de métodos"""

    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(self, *args, **kwargs)
                except exceptions as e:
                    if attempt == max_attempts:
                        print(
                            f"❌ Falha após {max_attempts} tentativas em {func.__name__}: {e}"
                        )
                        raise
                    print(
                        f"⚠️ Tentativa {attempt}/{max_attempts} falhou em {func.__name__}: {e}"
                    )
                    time.sleep(delay * attempt)

        return wrapper

    return decorator


class Scrapper:
    def __init__(self, max_retries=3):
        self.max_retries = max_retries
        self.playwright = sync_playwright().start()

        # Detecta se estamos rodando dentro de PyInstaller
        if getattr(sys, "frozen", False):
            # Caminho dentro do .exe
            self.chromium_path = os.path.join(sys._MEIPASS, "playwright/.local-browsers/chromium-1187/chrome-win/chrome.exe")
        else:
            # Caminho normal na venv (Playwright instalado)
            self.chromium_path = r"C:\Users\zryyh\AppData\Local\ms-playwright\chromium-1187\chrome-win\chrome.exe"
            
        self.browser = self.playwright.chromium.launch(executable_path=self.chromium_path, headless=False)

    @retry(max_attempts=10, delay=2, exceptions=(PlaywrightTimeout, Exception))
    def get_tournaments(self, data):
        page = self.browser.new_page()
        try:
            response = page.goto(
                f"{url}api/v1/sport/football/scheduled-events/{data}", timeout=60000
            )
            result = response.json()
            return result
        finally:
            page.close()

    @retry(max_attempts=10, delay=2, exceptions=(PlaywrightTimeout, Exception))
    def get_statistics(self, id):
        page = self.browser.new_page()
        try:
            response = page.goto(f"{url}api/v1/event/{id}/statistics", timeout=60000)
            dados = response.json()
            config = load_json("config.json")
            return processar_estatisticas(dados, config)
        finally:
            page.close()

    @retry(max_attempts=10, delay=2, exceptions=(PlaywrightTimeout, Exception))
    def get_odds(self, name, cod, id):
        page = self.browser.new_page()
        try:
            page.goto(
                f"{url}pt/football/match/{name}/{cod}#id:{id},tab:statistics",
                timeout=60000,
            )

            time_home = page.locator(f"xpath={xpaths['time_1']}")
            odd_home = page.locator(f"xpath={xpaths['odd_1']}")
            time_away = page.locator(f"xpath={xpaths['time_2']}")
            odd_away = page.locator(f"xpath={xpaths['odd_2']}")

            result = analisar_jogo(
                {
                    "casa": {
                        "nome": time_home.all_inner_texts()[0],
                        "odd": odd_home.all_inner_texts()[0],
                    },
                    "visitante": {
                        "nome": time_away.all_inner_texts()[0],
                        "odd": odd_away.all_inner_texts()[0],
                    },
                }
            )
            return result
        finally:
            page.close()

    def close(self):
        """Fecha o browser e o playwright"""
        try:
            self.browser.close()
        except:
            pass
        try:
            self.playwright.stop()
        except:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
