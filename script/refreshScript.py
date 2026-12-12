from typing import List

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.wait import WebDriverWait

from script.baseScript import BaseScript


class RefreshScript(BaseScript):
    MARKETPLACE_URL = "https://www.facebook.com/marketplace/selling/renew_listings/?is_routable_dialog=true"

    def __init__(self, db, accounts: List[str], refresh: bool):
        super().__init__(db)
        self.refresh = refresh
        self.run_for_accounts(accounts, self.renew_listings,
                              "Błąd podczas odświeżania ogłoszeń na kontach o nazwach: ")

    def renew_listings(self, driver, account):
        driver.get(self.MARKETPLACE_URL)
        while True:
            try:
                refresh_buttons = WebDriverWait(driver, 60).until(
                    ec.presence_of_all_elements_located((By.XPATH, "(//div[@aria-label='Odnów'])")))
            except TimeoutException:
                break  # brak (kolejnych) ogłoszeń do odnowienia
            for refresh_button in refresh_buttons:
                refresh_button.click()
            if not self.refresh:
                break
            driver.refresh()
