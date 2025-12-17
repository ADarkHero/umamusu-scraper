
import requests
from bs4 import BeautifulSoup

url = "https://umamusu.wiki/Game:List_of_Skills"
response = requests.get(url)
soup = BeautifulSoup(response.content, "html.parser")

# Find headlines
headlines = soup.find_all(class_="mw-headline")
for h in headlines[:5]:
    print(f"Headline: {h.text}")
    # find next table
    table = h.find_next("table")
    if table:
        print(f"  Found table with {len(table.find_all('tr'))} rows")
        headers = [th.text.strip() for th in table.find_all('th')]
        print(f"  Headers: {headers}")
