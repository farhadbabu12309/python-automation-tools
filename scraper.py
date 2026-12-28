import csv
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


def scrape_data():
    base_url = "https://quotes.toscrape.com/"
    url = base_url
    all_quotes = []
    seen = set()
    page = 0

    while url:
        page += 1
        try:
            response = requests.get(url, timeout=10)
        except requests.RequestException:
            print("[!] ইন্টারনেটের সাথে কানেক্ট করা যায়নি। আবার চেষ্টা করো।")
            return

        if response.status_code != 200:
            print(f"[!] ওয়েবসাইট খুলল না (কোড: {response.status_code})।")
            return

        soup = BeautifulSoup(response.text, 'html.parser')
        quotes = soup.find_all('div', class_='quote')

        for item in quotes:
            text_el = item.find('span', class_='text')
            author_el = item.find('small', class_='author')
            if not text_el or not author_el:
                continue
            text = text_el.text.strip()
            author = author_el.text.strip()
            if text in seen:
                continue
            seen.add(text)
            all_quotes.append([text, author])

        print(f"[*] পাতা {page}: এখন পর্যন্ত {len(all_quotes)} টা উক্তি পাওয়া গেছে...")

        next_link = soup.find('li', class_='next')
        if next_link and next_link.find('a'):
            url = urljoin(base_url, next_link.find('a')['href'])
        else:
            url = None

    with open('data.csv', 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['Quote', 'Author'])
        writer.writerows(all_quotes)

    print(f"[✓] ডেটা সফলভাবে data.csv ফাইলে সেভ হয়েছে! মোট {len(all_quotes)} টা উক্তি, {page} টা পাতা থেকে।")


if __name__ == "__main__":
    scrape_data()
