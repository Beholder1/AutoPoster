import random
import time

import selenium.common.exceptions
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

from script.baseScript import BaseScript


class MainScript(BaseScript):
    def __init__(self, db, hide: bool, accounts, products, images):
        super().__init__(db)
        self.hide = hide
        # Produkt i numery jego zdjęć muszą być tasowane razem.
        self.listings = list(zip(products, images))
        self.locations = [location[0] for location in self.db.fetch("localizations", "localization")]
        self.run_for_accounts(accounts, self.post_listings, "Błąd podczas wrzucania kont o nazwach: ")

    def post_listings(self, driver, account):
        random.shuffle(self.listings)
        for product_name, image_numbers in self.listings:
            self.post_listing(driver, product_name, image_numbers)

    def post_listing(self, driver, product_name, image_numbers):
        product = self.db.find_product_by_name(product_name)
        category = random.choice(self.db.find_all_product_categories_by_product_id(product[0]))[0]

        # Przejście do postowania ogłoszenia
        driver.get("https://www.facebook.com/marketplace/create/item")
        time.sleep(4)

        # Zapamiętaj
        try:
            remember = WebDriverWait(driver, 10).until(
                ec.presence_of_element_located((By.XPATH, "//div[@aria-label='Zamknij']")))
            remember.click()
        except Exception:
            pass

        # Zdjęcia
        all_images = self.db.find_all_images_by_product(product_name)
        paths = "\n".join(all_images[int(number) - 1][0] for number in image_numbers)
        photos = WebDriverWait(driver, 10).until(
            ec.presence_of_element_located((By.XPATH, "//input[@accept='image/*,image/heif,image/heic']")))
        photos.send_keys(paths)

        # Tytuł
        inputs = driver.find_elements(By.TAG_NAME, "input")
        inputs[5].send_keys(product[2])

        # Cena
        inputs[6].send_keys(product[3])

        # Kategoria
        combos = driver.find_elements(By.CSS_SELECTOR, '[role="combobox"]')
        combos[1].click()
        time.sleep(1)
        tools = driver.find_elements(By.XPATH, "//div[@role='dialog']//div[@role='button']")
        tools[len(tools) - 1 - (26 - category)].click()

        # Stan
        time.sleep(5)
        stan = combos[2]
        stan.click()
        time.sleep(5)
        new_xpath = (By.XPATH, "//span[normalize-space()='Nowy']")
        try:
            new_option = WebDriverWait(driver, 5).until(ec.presence_of_element_located(new_xpath))
        except selenium.common.exceptions.StaleElementReferenceException:
            stan.click()
            new_option = WebDriverWait(driver, 5).until(ec.presence_of_element_located(new_xpath))
        new_option.click()

        # Opis
        driver.find_elements(By.TAG_NAME, "textarea")[0].send_keys(product[4])

        # Lokalizacja
        span_element = driver.find_element(By.XPATH, "//span[text()='Lokalizacja']")
        parent_div = span_element.find_element(By.XPATH, "./parent::div")
        location = parent_div.find_element(By.XPATH, ".//input")
        time.sleep(5)
        location.send_keys(Keys.BACKSPACE * 30 + random.choice(self.locations))
        location.click()
        time.sleep(5)
        location.send_keys(Keys.ARROW_DOWN + Keys.ENTER)

        # Ukryj przed znajomymi
        if self.hide:
            hide_before_friends = driver.find_elements(By.XPATH, "(//div[@role='switch'])[2]")
            hide_before_friends[-1].click()

        try:
            # Dalej
            driver.find_element(By.XPATH, "//div[@aria-label='Dalej']").click()
        except selenium.common.exceptions.NoSuchElementException:
            pass

        # Opublikuj
        time.sleep(5)
        driver.find_element(By.XPATH, "//div[@aria-label='Opublikuj']").click()

        time.sleep(3)
