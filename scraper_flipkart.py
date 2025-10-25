import time
import random
import undetected_chromedriver as uc
uc.Chrome.__del__ = lambda self: None
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

PRICE_SELECTORS = [
    "div.Nx9bqj.CxhGGd",
    "div.Nx9bqj.CxhGGd.yKS4la",
]

TITLE_SELECTORS = [
    ".VU-ZEz",
]

def scrape_flipkart_price(url, driver):
    print(f"\nScraping Flipkart URL: {url}")

    driver.get(url)
    time.sleep(2 + random.random() * 2)
    time.sleep(3)

    title = ""
    for sel in TITLE_SELECTORS:
        try:
            el = driver.find_element(By.CSS_SELECTOR, sel)
            title = el.text
            print(f"Title found with selector: {sel} --> {title}")
            if title:
                break
        except NoSuchElementException:
            print(f"Title selector failed: {sel}")
            continue

    price = None
    for sel in PRICE_SELECTORS:
        try:
            el = driver.find_element(By.CSS_SELECTOR, sel)
            price_text = el.text.replace("₹", "").replace(",", "").strip()
            if price_text:
                price = float(price_text)
                print(f"Price found with selector: {sel} --> {price}")
                break
        except NoSuchElementException:
            print(f"Price selector failed: {sel}")
            continue
        except ValueError:
            print(f"Failed to convert price text: {el.text}")

    if not title:
        print("Title not found")
    if not price:
        print("Price not found")

    return price, title

def scrape_multiple_urls(urls):
    options = uc.ChromeOptions()
    options.headless = True
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/116.0.5845.179 Safari/537.36"
    )

    results = []
    driver = uc.Chrome(options=options)

    try:
        for url in urls:
            price, title = scrape_flipkart_price(url, driver)
            results.append({"url": url, "title": title, "price": price})
            time.sleep(random.uniform(2, 5))
    finally:
        driver.quit()
        del driver

    return results

if __name__ == "__main__":
    urls = [
        # "https://www.flipkart.com/sample",
    ]
    scraped_data = scrape_multiple_urls(urls)
    print("\nFinal Results:")
    for item in scraped_data:
        print(item)