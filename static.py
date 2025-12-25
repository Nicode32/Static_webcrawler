import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import os

START_URL = "https://info.cern.ch/hypertext/WWW/TheProject.html8" 
OUTPUT_DIR = "output"

os.makedirs(OUTPUT_DIR, exist_ok=True)

visited = set()
queue = [START_URL]
domain = urlparse(START_URL).netloc

html_tags = {}
css_files = set()
js_files = set()
texts = []

def same_domain(url):
    netloc = urlparse(url).netloc
    return netloc == "" or netloc == domain

while queue:
    url = queue.pop(0)

    if url in visited:
        continue

    visited.add(url)
    print("Crawling:", url)

    try:
        html = requests.get(url, timeout=5).text
    except:
        continue

    soup = BeautifulSoup(html, "html.parser")

    
    for tag in soup.find_all(True):
        tag_name = tag.name
        html_tags.setdefault(tag_name, set()).add(str(tag))


    for a in soup.find_all("a", href=True):
        full = urljoin(url, a["href"])
        if same_domain(full) and full not in visited:
            queue.append(full)

    
    for link in soup.find_all("link", rel="stylesheet"):
        css_files.add(urljoin(url, link.get("href")))

    
    for script in soup.find_all("script", src=True):
        js_files.add(urljoin(url, script.get("src")))

    
    texts.append(soup.get_text(separator=" ", strip=True))



with open(f"{OUTPUT_DIR}/html_tags.txt", "w", encoding="utf-8") as f:
    for tag, values in html_tags.items():
        f.write(f"\n===== <{tag}> =====\n")
        for v in values:
            f.write(v + "\n")

with open(f"{OUTPUT_DIR}/css_files.txt", "w") as f:
    for css in css_files:
        f.write(css + "\n")

with open(f"{OUTPUT_DIR}/js_files.txt", "w") as f:
    for js in js_files:
        f.write(js + "\n")

with open(f"{OUTPUT_DIR}/text_content.txt", "w", encoding="utf-8") as f:
    for t in texts:
        f.write(t + "\n")

print("\n DONE")
print("Pages crawled:", len(visited))
