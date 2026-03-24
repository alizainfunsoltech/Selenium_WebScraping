import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from urllib.parse import urljoin

# ================= SETUP =================

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get("http://books.toscrape.com")

BASE_URL = "http://books.toscrape.com/"

# ================= CSV =================

file = open("books_selenium.csv", "w", newline="", encoding="utf-8")
writer = csv.writer(file)

writer.writerow([
    "Title", "Price", "Rating", "Stock",
    "UPC", "Category", "Description", "Image"
])

# ================= SCRAPER =================

page_count = 0

while page_count < 2:
    page_count += 1

time.sleep(2)
current_page = driver.current_url

# GET PRODUCTS
books = driver.find_elements(By.CLASS_NAME, "product_pod")
links = []

# COLLECT LINKS
for book in books:
    link = book.find_element(By.TAG_NAME, "a").get_attribute("href")
    links.append(link)

# LOOP PRODUCTS
for link in links:
    driver.get(link)
    time.sleep(2)

    try:
        # BASIC
        title = driver.find_element(By.TAG_NAME, "h1").text
        price = driver.find_element(By.CLASS_NAME, "price_color").text
        stock = driver.find_element(By.CLASS_NAME, "instock").text.strip()

        # RATING
        rating = driver.find_element(By.CLASS_NAME, "star-rating").get_attribute("class")
        rating = rating.replace("star-rating", "").strip()

        # DESCRIPTION
        try:
            description = driver.find_element(By.ID, "product_description") \
                .find_element(By.XPATH, "following-sibling::p").text
        except:
            description = ""

        # UPC
        rows = driver.find_elements(By.XPATH, "//table//tr")
        upc = ""

        for row in rows:
            key = row.find_element(By.TAG_NAME, "th").text
            value = row.find_element(By.TAG_NAME, "td").text
            if key == "UPC":
                upc = value

        # CATEGORY
        try:
            category = driver.find_elements(By.CSS_SELECTOR, ".breadcrumb li a")[2].text
        except:
            category = ""

        # IMAGE
        image = driver.find_element(By.CSS_SELECTOR, ".item img").get_attribute("src")
        image = urljoin(BASE_URL, image)

        # SAVE
        writer.writerow([
            title, price, rating, stock,
            upc, category, description, image
        ])

        print(f"Saved: {title}")

    except Exception as e:
        print("Error:", e)

    # GO BACK TO LIST PAGE
    driver.get(current_page)
    time.sleep(1)

    # NEXT PAGE (IMPORTANT: outside product loop)
    try:
        next_btn = driver.find_element(By.CSS_SELECTOR, ".next a")
        next_btn.click()
    except:
        break

# ================= CLOSE =================

file.close()
driver.quit()

print("✅ Done! Data saved in books_selenium.csv")
