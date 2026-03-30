import asyncio
import aiohttp
import csv
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re

BASE_URL = "https://books.toscrape.com/"

# ================= CSV =================
file = open("books_async.csv", "w", newline="", encoding="utf-8")
writer = csv.writer(file)
writer.writerow([
    "Title", "Price", "Rating", "Stock",
    "UPC", "Category", "Description", "Image"
])
semaphore = asyncio.Semaphore(20)

# ================= FETCH PRODUCT =================
async def fetch_product(session, url):
    async with semaphore:
        async with session.get(url) as response:
            html = await response.text()
            soup = BeautifulSoup(html, "html.parser")
            try:
                title = soup.find("h1").text
                price = soup.find("p", class_="price_color").text
                stock_text = soup.find("p", class_="availability").text
                stock = int(re.search(r'\d+', stock_text).group())
                rating = soup.find("p", class_="star-rating")["class"][1]
                desc_tag = soup.find("div", id="product_description")
                description = desc_tag.find_next_sibling("p").text if desc_tag else ""
                rows = soup.select("table tr")
                upc = ""
                for row in rows:
                    if row.th.text == "UPC":
                        upc = row.td.text
                breadcrumbs = soup.select(".breadcrumb li a")
                category = breadcrumbs[2].text if len(breadcrumbs) > 2 else ""
                image = soup.select_one(".item img")["src"]
                image = urljoin(BASE_URL, image)
                print(f"{title}")
                return [
                    title, price, rating, stock,
                    upc, category, description, image
                ]

            except Exception as e:
                print("Error:", e)
                return None

# ================= GET ALL LINKS =================
async def get_all_links(session):
    page_url = BASE_URL
    all_links = []
    while True:
        print(f"Fetching page: {page_url}")
        async with session.get(page_url) as response:
            html = await response.text()
            soup = BeautifulSoup(html, "html.parser")
            links = [
                urljoin(page_url, a["href"])
                for a in soup.select(".product_pod h3 a")
            ]
            all_links.extend(links)
            next_btn = soup.select_one(".next a")
            if next_btn:
                page_url = urljoin(page_url, next_btn["href"])
            else:
                break
    return all_links

# ================= MAIN =================
async def main():
    async with aiohttp.ClientSession() as session:
        all_links = await get_all_links(session)
        print(f"Total products: {len(all_links)}")
        tasks = [fetch_product(session, link) for link in all_links]
        results = await asyncio.gather(*tasks)
        for row in results:
            if row:
                writer.writerow(row)

# ================= RUN =================
asyncio.run(main())
file.close()
print("Done! All pages scraped.")