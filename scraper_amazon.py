import time
import random
import undetected_chromedriver as uc
uc.Chrome.__del__ = lambda self: None
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

TITLE_SELECTORS = [
    "#productTitle",
    "span#title",         
]

PRICE_SELECTORS = [
    "span.a-offscreen",       
    "span.a-price-whole",
]

def scrape_amazon_price(url, driver):
    print(f"\nScraping Amazon URL: {url}")

    driver.get(url)
    time.sleep(2 + random.random() * 2)
    time.sleep(3)

    title = ""
    for sel in TITLE_SELECTORS:
        try:
            el = driver.find_element(By.CSS_SELECTOR, sel)
            title = el.text.strip()
            if title:
                print(f"Title found with selector: {sel} --> {title}")
                break
        except NoSuchElementException:
            continue

    price = None

    try:
        offscreen_el = driver.find_element(By.CSS_SELECTOR, "span.a-offscreen")
        text = offscreen_el.get_attribute("innerText").replace("₹","").replace(",","").split()[0]
        price = float(text)
        print(f"Price found using .a-offscreen --> {price}")
    except Exception as e:
        price = None
        try:
            whole = driver.find_element(By.CSS_SELECTOR, "span.a-price-whole").text.replace(",", "")
            frac_el = driver.find_elements(By.CSS_SELECTOR, "span.a-price-fraction")
            frac = frac_el[0].text if frac_el else "0"
            price = float(f"{whole}.{frac}")
            print(f"Price found using .a-price-whole/.a-price-fraction --> {price}")
        except Exception as e2:
            print("Price not found")

    if not title:
        print("Title not found")
    if price is None:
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
            price, title = scrape_amazon_price(url, driver)
            results.append({"url": url, "title": title, "price": price})
            time.sleep(random.uniform(2, 5))
    finally:
        driver.quit()
        del driver

    return results

if __name__ == "__main__":
    urls = [
        # "https://www.amazon.in/sample",
    ]
    scraped_data = scrape_multiple_urls(urls)
    print("\nFinal Results:")
    for item in scraped_data:
        print(item)