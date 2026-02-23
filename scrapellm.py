from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def naive_chatgpt_scraper(prompt_text):
    options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(options=options)

    try:
        print("Navigating to ChatGPT...")
        driver.get("https://chatgpt.com")

        print("Waiting for the prompt box to render...")
        prompt_box = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "prompt-textarea"))
        )

        print(f"Typing prompt: '{prompt_text}'")
        prompt_box.send_keys(prompt_text)
        time.sleep(1)
        prompt_box.send_keys(Keys.RETURN)

        print("Waiting for response generation...")
        response_element = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "[data-message-author-role='assistant']"))
        )

        print("\nResponse Captured:")
        print(response_element.text)

    except Exception as e:
        print(f"\nScript Failed (As Expected): {type(e).__name__}")
        print("Bot detection likely intercepted the request before the DOM loaded.")
        
    finally:
        print("Closing browser...")
        driver.quit()

if __name__ == "__main__":
    test_prompt = "What is the capital of France?"
    naive_chatgpt_scraper(test_prompt)