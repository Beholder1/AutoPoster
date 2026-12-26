import os
import random
import shutil
import sys
import time
import traceback

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver import ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

if getattr(sys, 'frozen', False):
    PROJECT_ROOT: str = os.path.dirname(os.path.abspath(str(sys.executable)))
else:
    PROJECT_ROOT: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class BaseScript:
    PROFILES_DIR = os.path.join(PROJECT_ROOT, 'profiles')

    # Katalogi cache w profilu Chrome (względem katalogu profilu). Chrome odbudowuje je sam,
    # a sesja logowania (Default/Network/Cookies, Local State) zostaje nietknięta.
    CACHE_DIRS = (
        os.path.join('Default', 'Cache'),
        os.path.join('Default', 'Code Cache'),
        os.path.join('Default', 'GPUCache'),
        os.path.join('Default', 'Download Service'),
        os.path.join('Default', 'DawnWebGPUCache'),
        os.path.join('Default', 'DawnGraphiteCache'),
        'optimization_guide_model_store',
        'ShaderCache',
        'GrShaderCache',
        'GraphiteDawnCache',
        'component_crx_cache',
    )

    def __init__(self, db):
        self.db = db
        os.makedirs(self.PROFILES_DIR, exist_ok=True)

    def start_driver(self, profile: str = None):
        options = self.get_options(profile)
        driver = webdriver.Chrome(options=options)
        # Przełącz się na pierwsze okno, które faktycznie odpowiada.
        for handle in driver.window_handles:
            try:
                driver.switch_to.window(handle)
                driver.get_window_size()
                break
            except WebDriverException:
                continue
        return driver

    def run_for_accounts(self, accounts, action, error_message: str):
        """Dla każdego konta (w losowej kolejności) otwiera jego profil Chrome, loguje się
        i wywołuje action(driver, account). Konto trafia na listę błędów, gdy action rzuci
        wyjątek albo zwróci False. Przeglądarka jest zawsze zamykana."""
        random.shuffle(accounts)
        accounts_with_errors = []
        for account in accounts:
            profile = self.db.get_or_create_profile(account, self.PROFILES_DIR)
            driver = self.start_driver(profile)
            try:
                if self.facebook_login(driver, account) and action(driver, account) is False:
                    accounts_with_errors.append(account)
            except BaseException:
                accounts_with_errors.append(account)
                print(traceback.format_exc())
            finally:
                try:
                    driver.quit()
                except Exception:
                    pass
                self.clear_profile_cache(profile)
        if accounts_with_errors:
            print(error_message, accounts_with_errors)

    def clear_profile_cache(self, profile: str):
        """Usuwa cache przeglądarki z profilu (po zamknięciu Chrome), żeby profile nie rosły."""
        if not profile:
            return
        for cache_dir in self.CACHE_DIRS:
            shutil.rmtree(os.path.join(self.PROFILES_DIR, profile, cache_dir), ignore_errors=True)

    def get_options(self, profile: str = None):
        options = ChromeOptions()
        options.add_argument("--disable-infobars")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-search-engine-choice-screen")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-first-run")
        options.add_argument("--no-default-browser-check")
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36"
        )
        if profile:
            profile_path = os.path.join(self.PROFILES_DIR, profile)
            os.makedirs(profile_path, exist_ok=True)
            options.add_argument(f"--user-data-dir={profile_path}")
        # Pass the argument 1 to allow and 2 to block
        options.add_experimental_option("prefs", {
            "profile.default_content_setting_values.notifications": 2
        })
        return options

    def facebook_login(self, driver, account_name):
        driver.get("https://facebook.com")
        time.sleep(random.uniform(2, 5))
        if not driver.find_elements(By.XPATH, "//input[@type='password']"):
            return True

        try:
            cookies = driver.find_elements(By.XPATH, "//div[@role='button']")[-2]
            cookies.click()
            time.sleep(random.uniform(2, 5))
        except Exception:
            pass

        try:
            email_elem = driver.find_element(By.XPATH, "//input[@type='text']")
            email_elem.send_keys(self.db.getA("email", account_name))

            password_elem = driver.find_element(By.XPATH, "//input[@type='password']")
            password_elem.send_keys(self.db.getA("password", account_name))

            password_elem.send_keys(Keys.ENTER)
            time.sleep(4)
        except Exception:
            pass

        print("Dokończ logowanie ręcznie (checkpoint/2FA) i zamknij przeglądarkę — "
              "sesja zapisze się w profilu i kolejne uruchomienia pójdą automatem.")
        while True:
            try:
                if not driver.window_handles:
                    break
            except WebDriverException:
                break
            time.sleep(1)
        return False
