import requests
from bs4 import BeautifulSoup
from typing import List

def get_competitor_websites(brand_name: str, brand_url: str) -> List[str]:
    """
    Use a simple web search to find competitor Shopify stores.
    This is a naive implementation using Bing search (can be improved with APIs).
    """
    query = f"{brand_name} competitors shopify stores"
    search_url = f"https://www.bing.com/search?q={query.replace(' ', '+')}"
    try:
        resp = requests.get(search_url, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')
        links = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            if 'shopify.com' in href or '/products' in href or '/collections' in href:
                if brand_url not in href and href.startswith('http'):
                    links.append(href)
        # Deduplicate and limit to top 3 competitors
        return list(dict.fromkeys(links))[:3]
    except Exception:
        return []
