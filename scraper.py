import requests
from bs4 import BeautifulSoup
import csv

def scrape_data():
    url = "https://quotes.toscrape.com/"
    response = requests.get(url)
    
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        quotes = soup.find_all('div', class_='quote')
        
        with open('data.csv', 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Quote', 'Author'])
            
            for item in quotes:
                text = item.find('span', class_='text').text
                author = item.find('small', class_='author').text
                writer.writerow([text, author])
                
        print("[✓] ডেটা সফলভাবে data.csv ফাইলে সেভ হয়েছে!")
    else:
        print("[!] ওয়েবসাইটের সাথে কানেক্ট করা যায়নি।")

if __name__ == "__main__":
    scrape_data()
