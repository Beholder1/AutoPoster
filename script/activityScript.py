import random
import time
from typing import List

from selenium.common.exceptions import ElementClickInterceptedException, WebDriverException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.wait import WebDriverWait

from script.baseScript import BaseScript


class ActivityScript(BaseScript):
    HOME_URL = "https://www.facebook.com/"

    # Reakcje pojawiające się w pasku po najechaniu na "Lubię to!" (polskie etykiety):
    # "Lubię to!" - kciuk w górę, "Super" - serduszko.
    REACTIONS = ["Lubię to!", "Super"]

    # Przycisk "Lubię to!" pod postem. Facebook (stan: 2026-12) etykietuje go
    # "Zareaguj „Lubię to!” na post <autor>"; starszy interfejs miał samo "Lubię to!".
    # Elementy paska reakcji (role=listitem) też mają etykietę "Lubię to!" - wykluczamy je.
    LIKE_LABEL_PREFIX = "Zareaguj „Lubię to!”"
    LIKE_XPATH = ("//div[@role='button' and not(ancestor::div[@role='listitem']) and "
                  "(@aria-label='Lubię to!' or starts-with(@aria-label, 'Zareaguj „Lubię to!”'))]")
    # Serduszko w pasku reakcji rozwijanym po najechaniu na "Lubię to!".
    LOVE_XPATH = "//div[@role='listitem']/div[@aria-label='Super' and @role='button']"

    # Zabezpieczenie przed nieskończonym przewijaniem, gdy feed nie doładowuje nowych postów.
    MAX_EMPTY_SCROLLS = 10

    def __init__(self, db, accounts: List[str], number_of_posts: int):
        super().__init__(db)
        self.number_of_posts = number_of_posts
        self.run_for_accounts(accounts, self.react_to_feed,
                              "Błąd podczas symulowania aktywności na kontach o nazwach: ")

    def react_to_feed(self, driver, account) -> bool:
        """Reaguje na posty z feedu; zwraca False, gdy nie udało się dobić do zadanej liczby."""
        driver.get(self.HOME_URL)
        time.sleep(random.uniform(3, 6))

        reacted = 0
        processed = set()
        empty_scrolls = 0
        while reacted < self.number_of_posts and empty_scrolls < self.MAX_EMPTY_SCROLLS:
            progress = False
            for like_button in driver.find_elements(By.XPATH, self.LIKE_XPATH):
                if reacted >= self.number_of_posts:
                    break
                if like_button.id in processed:
                    continue
                processed.add(like_button.id)
                try:
                    if self.react(driver, like_button):
                        reacted += 1
                        progress = True
                        time.sleep(random.uniform(2, 4))
                    else:
                        print(f"[{account}] Kliknięcie nie zmieniło stanu przycisku - pomijam post.")
                except Exception as e:
                    # Pojedynczy post może być nieklikany (reklama, znikający element) - pomiń go.
                    print(f"[{account}] Nie udało się zareagować na post: {type(e).__name__}")

            if progress:
                empty_scrolls = 0
            else:
                empty_scrolls += 1
                # Brak nowych postów do reakcji - przewiń, aby doładować feed.
                driver.execute_script("window.scrollBy(0, 1200);")
                time.sleep(random.uniform(2, 4))

        print(f"[{account}] Reakcje: {reacted}/{self.number_of_posts}")
        return reacted >= self.number_of_posts

    def react(self, driver, like_button) -> bool:
        """Reaguje na post i zwraca True tylko, gdy przycisk faktycznie zmienił stan."""
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", like_button)
        time.sleep(random.uniform(1, 2))

        if random.choice(self.REACTIONS) == "Super":
            # Najedź na "Lubię to!", aby rozwinąć pasek reakcji, a następnie kliknij serduszko.
            try:
                ActionChains(driver).move_to_element(like_button).perform()
                love = WebDriverWait(driver, 5).until(
                    ec.element_to_be_clickable((By.XPATH, self.LOVE_XPATH)))
                love.click()
                time.sleep(1)
            except WebDriverException:
                pass  # pasek reakcji się nie rozwinął - niżej zwykłe "Lubię to!"

        if not self.is_reacted(like_button):
            try:
                like_button.click()
            except ElementClickInterceptedException:
                pass  # coś zasłania przycisk - niżej kliknięcie przez JS
            time.sleep(1)

        if not self.is_reacted(like_button):
            driver.execute_script("arguments[0].click();", like_button)
            time.sleep(1)

        return self.is_reacted(like_button)

    @classmethod
    def is_reacted(cls, like_button) -> bool:
        # Po reakcji Facebook zmienia aria-label przycisku na "Usuń reakcję <reakcja> z posta <autor>".
        label = like_button.get_attribute("aria-label") or ""
        return label != "Lubię to!" and not label.startswith(cls.LIKE_LABEL_PREFIX)
