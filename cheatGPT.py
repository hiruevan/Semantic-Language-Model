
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
    browser.pause(1)

    browser.web_wait.until(
        lambda driver: len(driver.find_elements(
            By.CSS_SELECTOR,
            '[data-message-role="assistant"]'
        )) > 0
    )

    browser.pause(0.5)
    browser.web_wait.until(
        lambda driver: (
            driver.find_elements(
                By.CSS_SELECTOR,
                '[data-message-role="assistant"]'
            )[-1].get_attribute("data-message-complete") is not None
        )
    )

    out = browser.get_last_response()
    print(out)

    return out

# Test
if __name__ == "__main__":
    doc = """
    THE AVARAN EXPANSE
Master Series Bible — Version 2.3
Working canon · December 2026 · Reconciled edition
I. SERIES OVERVIEW
1. The Series
The Avaran Expanse is a fifteen-book science-fantasy series following multiple civilizations across thousands of years and, ultimately, across the end of an entire universe. The story begins with the ancient history of Veythra, the origins of the Aethari and Ionthari, the departure from their ancestral world, and the disappearance of the Dragons. It develops into an interplanetary conflict involving the expansion of the Ionthari Empire, the conquest of Lyranth, the displacement of the Veyrans, and the political struggles surrounding the Basin on Orthell. Eventually, the series moves beyond conventional political and military conflict. The return of the Ladoes reveals that the universe itself has a finite lifespan. The civilizations of the Expanse have been living within a cosmic cycle that predates their recorded histories. The series explores the rise and fall of civilizations, the distortion of history, the consequences of fear, and the importance of preserving identity and memory. Its final question is not simply whether life can survive the end of the universe, but whether anything meaningful can continue when everything familiar disappears.
2. Series Structure
15 novels · 3 eras
Origins Trilogy — Books 1–3
The ancient history of the Expanse, the departure from Veythra, the Dragonknights, and Dragonfall.
The First Departure
The Last Dragonknight
The Last Dragons
Ion War — Books 4–9
The Ionthari Empire, the conquest and liberation of Lyranth, the Basin conflict on Orthell, the Unconquered movement, and the collapse of Ionthar. 4. The Displaced 5. Liberation 6. The Forgotten Blood 7. The Unconquered 8. The Fall of Ionthar 9. Ashes of Kharos
Ladoe War — Books 10–15
The Aethari Reclamation, the return to Veythra, the revelation of the cosmic cycle, and the beginning of another universe. 10. The Invasion 11. The Alliance 12. The Divided 13. The Road to Veythra 14. The Last Day 15. A New Beginning
3. Core Themes
The following themes remain consistent throughout the series:
History is not necessarily truth. Archives, traditions, religion, and propaganda can preserve information while simultaneously distorting its meaning.
Survival does not justify conquest. A civilization's fear of extinction does not give it the right to destroy another.
People are not their governments. The Ionthari Empire does not represent every Ionthari, just as the Aethari Reclamation does not represent every Aethari.
Fear creates its own disasters. The Mas, Ionthari, and Aethari demonstrate how attempts to prevent catastrophe can produce new catastrophes.
Tradition can preserve wisdom and conceal wrongdoing. The Aethari archives, religious customs, and understanding of the Cradle Fields demonstrate this conflict.
Identity can outlast physical existence. The final Ladoe song connects memory, identity, and the continuation of life.
The end is not necessarily the opposite of a beginning. The final book demonstrates that rebuilding is possible even when the old universe no longer exists.
II. COSMOLOGY AND THE ORIGIN OF LIFE
4. Maethra
Maethra is a foundational figure in the cosmological history of the Expanse. Maethra's death is one of the most consequential events in the history of existence. It is connected to the emergence of two distinct forms of life: the Ionthari and the Ladoes. Both species are consequences of the same ancient event, although they developed in fundamentally different directions. The Ionthari eventually became a conventional biological species capable of establishing civilizations, developing technology, and building political institutions. The Ladoes developed a relationship with the continuation of the universe and the transition between successive universes. Their shared origin does not establish that they are biologically related or that they represent opposing moral forces. The exact mechanisms through which Maethra's death produced them remain unresolved in-universe, though later Ladoe War revelations connect Maethra's sacrifice to the Ladoes' role as cosmic seeds.
5. The Ladoes
The Ladoes are ancient beings connected to Maethra, Veythra, the Aethari, and the lifecycle of the universe. They are not simply an invading species or an ordinary biological civilization. Their existence is connected to the continuation of life across successive universes. Their behavior is frequently misunderstood by younger civilizations, particularly during the Ladoe War.
Established characteristics
They communicate through song.
Their songs interact with the energies of the universe.
They gather at Veythra as the universe approaches its end.
Their songs participate in the transition between universes.
They can be influenced or controlled through bridle-songs.
They have a biological and historical connection to the Aethari.
They have a relationship with the Cradle Fields.
Their behavior during the Ladoe War appears sorrowful or reluctant.
The Ladoes should not be portrayed as a conventional enemy. Their apparent invasion is connected to a much older process that the civilizations of the Expanse do not initially understand.
5.1. Ladoe Development and Aethari Transformation
The Aethari have a unique biological connection to the Ladoes. Certain Aethari elders who are present on Veythra undergo a transformation into Ladoe larvae. The transformation depends on the unique energy surrounding Veythra. Established rules:
Being an Aethari elder is not sufficient to guarantee transformation.
The individual must be physically present on Veythra.
Veythra's surrounding energy enables the transformation.
Only some elders undergo the process.
The resulting being is a Ladoe larva (curled pale shapes in the soil), not an immediately mature Ladoe.
Aethari elders elsewhere in the Expanse do not automatically transform.
5.2. The Cradle Fields
The Cradle Fields are located on Veythra and are central to ancient Aethari religious traditions. Their actual purpose is connected to the transformation of certain Aethari elders into Ladoe larvae. The Aethari interpret the Fields as a burial ground or sacred resting place, while their actual biological and cosmological function is considerably more complex. Their true nature becomes particularly important in The Road to Veythra and The Last Day.
"""
    print(prompt("Okay, write chapter one of Ion War book I: The Displaced" + "\n" + doc))