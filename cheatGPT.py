
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import time

# config

HEADLESS = False
DEFAULT_TIMEOUT = 60

# Browser framework

class Browser:

    def __init__(self):
        options = Options()

        if HEADLESS:
            options.add_argument("--headless=new")
            options.add_argument("--window-size=1365,900")
            options.add_argument("--force-device-scale-factor=1")
        else:
            options.add_argument("--start-maximized")

        self.driver = webdriver.Chrome(options=options)
        self.web_wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)

    def open(self, url):
        self.driver.get(url)

    def find(self, selector, by=By.CSS_SELECTOR):
        return self.web_wait.until(
            EC.visibility_of_element_located((by, selector))
        )

    def click(self, selector, by=By.CSS_SELECTOR):
        element = self.web_wait.until(
            EC.element_to_be_clickable((by, selector))
        )
        element.click()

    def type(self, selector, text, by=By.CSS_SELECTOR):
        element = self.find(selector, by)
        element.clear()
        element.send_keys(text)

    def write(self, selector, text, by=By.CSS_SELECTOR):
        element = self.find_textbox()

        element.click()
        element.send_keys(text)

        # print(f"Typed: {text}")

    def press(self, selector, key, by=By.CSS_SELECTOR):
        self.find(selector, by).send_keys(key)

    def select(self, selector, value, by=By.CSS_SELECTOR):
        Select(self.find(selector, by)).select_by_visible_text(value)

    def text(self, selector, by=By.CSS_SELECTOR):
        return self.find(selector, by).text

    def exists(self, selector, by=By.CSS_SELECTOR):
        return bool(self.driver.find_elements(by, selector))

    def wait_for(self, selector, by=By.CSS_SELECTOR):
        return self.find(selector, by)

    def scroll(self, amount=500):
        self.driver.execute_script(
            "window.scrollBy(0, arguments[0]);", amount
        )

    def screenshot(self, filename="screenshot.png"):
        self.driver.save_screenshot(filename)

    def refresh(self):
        self.driver.refresh()

    def back(self):
        self.driver.back()

    def execute(self, javascript, *args):
        return self.driver.execute_script(javascript, *args)

    def pause(self, seconds=1):
        time.sleep(seconds)

    def close(self):
        self.driver.quit()

    def find_textbox(self):
        selectors = [
            'textarea[data-mobile-composer-prompt]',
            '[contenteditable="true"][role="textbox"]',
            '[contenteditable="true"]',
            'textarea',
            'input[type="text"]'
        ]

        def locate(driver):
            for selector in selectors:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)

                for element in elements:
                    if element.is_displayed() and element.is_enabled():
                        return element

            return False

        try:
            return self.web_wait.until(locate)

        except Exception:
            print("\nCould not find textbox.")
            print("URL:", self.driver.current_url)
            print("Title:", self.driver.title)

            print("\nPage text:")
            print(self.driver.find_element(By.TAG_NAME, "body").text[:3000])

            self.screenshot("headless_debug.png")

            raise Exception("Could not find a usable textbox.")

    def get_last_response(self) -> str:
        selectors = [
            '[data-message-author-role="assistant"]',
            '[data-message-role="assistant"]'
        ]

        for selector in selectors:
            messages = self.driver.find_elements(By.CSS_SELECTOR, selector)

            if messages:
                last_message = messages[-1]

                return last_message.text

        return ""


# Autimation
def prompt_setup():
    global browser
    browser = Browser()

def prompt(message: str) -> str:
    browser.open("https://chatgpt.com")
    browser.pause(5)

    # Find the textbox and type the message
    textbox = browser.find_textbox()
    textbox.click()
    textbox.send_keys(message.replace("\n", " "))

    # Submit the message
    send_button = browser.web_wait.until(
        EC.element_to_be_clickable((
            By.CSS_SELECTOR,
            'button[aria-label="Send message"]'
        ))
    )
    send_button.click()

    # Wait for the assistant's response
    browser.pause()
    browser.web_wait.until(
        lambda driver: len(driver.find_elements(
            By.CSS_SELECTOR,
            '[data-message-role="assistant"]'
        )) > 0
    )
    
    browser.web_wait.until(
        lambda driver: (
            driver.find_elements(
                By.CSS_SELECTOR,
                '[data-message-role="assistant"]'
            )[-1].get_attribute("data-message-complete") is not None
        )
    )

    browser.pause()
    out = browser.get_last_response()
    print(out)

    return out

# Test
if __name__ == "__main__":
    print(prompt("Hello World!"))