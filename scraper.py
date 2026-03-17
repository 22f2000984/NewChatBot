# import requests
# from bs4 import BeautifulSoup

# def scrape(url):
#     try:
#         r = requests.get(url, timeout=10)
#         soup = BeautifulSoup(r.text, "html.parser")

#         # remove unwanted elements
#         for s in soup(["script", "style", "nav", "footer"]):
#             s.decompose()

#         text = soup.get_text(separator=" ", strip=True)
#         return text

#     except Exception as e:
#         print(f"Error scraping {url}: {e}")
#         return ""

import requests
from bs4 import BeautifulSoup

def scrape(url):
    r = requests.get(url)
    soup = BeautifulSoup(r.text, "html.parser")

    for s in soup(["script", "style"]):
        s.decompose()

    return soup.get_text(separator=" ")