
import requests
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from app.models import BrandContext, Product, Policy, FAQ, SocialHandle, ContactInfo



import logging
from fastapi import HTTPException

def fetch_shopify_insights(website_url: str) -> BrandContext:
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36'
    }
    # 1. Try to fetch product catalog from /products.json
    products = []
    try:
        base_url = str(website_url) if website_url is not None else ''
        resp = requests.get(urljoin(base_url, '/products.json'), timeout=10, headers=headers)
        logging.warning(f"[fetcher] GET /products.json status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            logging.warning(f"[fetcher] /products.json keys: {list(data.keys())}")
            raw_products = data.get('products', [])
            logging.warning(f"[fetcher] Number of products in JSON: {len(raw_products)}")
            if raw_products:
                logging.warning(f"[fetcher] First product sample: {raw_products[0]}")
            for prod in raw_products:
                handle = prod.get('handle')
                prod_url = urljoin(base_url, f"/products/{handle}") if handle else None
                image = None
                if prod.get('image') and isinstance(prod.get('image'), dict):
                    image = prod['image'].get('src')
                title = str(prod.get('title')) if prod.get('title') else None
                price = None
                if prod.get('variants') and isinstance(prod.get('variants'), list) and len(prod['variants']) > 0:
                    price = str(prod['variants'][0].get('price'))
                description = prod.get('body_html')
                if title:
                    products.append(Product(
                        title=title,
                        url=prod_url,
                        price=price,
                        image=image,
                        description=description
                    ))
            logging.warning(f"[fetcher] Number of products extracted: {len(products)}")
        else:
            logging.warning(f"[fetcher] /products.json response: {resp.text[:300]}")
    except Exception as e:
        logging.error(f"[fetcher] Exception fetching /products.json: {e}")

    # Fallback: Scrape products from /collections/all if /products.json fails or is empty
    if not products:
        try:
            collections_url = urljoin(base_url, '/collections/all')
            resp = requests.get(collections_url, timeout=10, headers=headers)
            logging.warning(f"[fetcher] GET /collections/all status: {resp.status_code}")
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'html.parser')
                for prod_card in soup.find_all(['div', 'li', 'article'], class_=lambda x: x and 'product' in x):
                    title_tag = prod_card.find(['h2', 'h3', 'a'], string=True)
                    title = title_tag.get_text(strip=True) if title_tag else None
                    link_tag = prod_card.find('a', href=True)
                    url = urljoin(base_url, link_tag['href']) if link_tag and link_tag['href'] else None
                    img_tag = prod_card.find('img')
                    image = img_tag['src'] if img_tag and img_tag.has_attr('src') else None
                    price_tag = prod_card.find(class_=lambda x: x and 'price' in x)
                    price = price_tag.get_text(strip=True) if price_tag else None
                    if title:
                        products.append(Product(title=title, url=url, price=price, image=image))
            else:
                logging.warning(f"[fetcher] /collections/all response: {resp.text[:300]}")
        except Exception as e:
            logging.error(f"[fetcher] Exception fetching /collections/all: {e}")


    if not products:
        raise HTTPException(status_code=401, detail="Website not found or not a Shopify store. (No products found)")

    # Return BrandContext with products and empty/defaults for other fields
    return BrandContext(
        brand_name=None,
        about=None,
        product_catalog=products,
        hero_products=[],
        policies=[],
        faqs=[],
        social_handles=[],
        contact_info=ContactInfo(),
        important_links={}
    )

    # Fallback: Scrape products from /collections/all if /products.json fails or is empty
    if not products:
        try:
            collections_url = urljoin(website_url, '/collections/all')
            resp = requests.get(collections_url, timeout=10, headers=headers)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'html.parser')
                for prod_card in soup.find_all(['div', 'li', 'article'], class_=lambda x: x and 'product' in x):
                    title_tag = prod_card.find(['h2', 'h3', 'a'], string=True)
                    title = title_tag.get_text(strip=True) if title_tag else None
                    link_tag = prod_card.find('a', href=True)
                    url = urljoin(website_url, link_tag['href']) if link_tag else None
                    img_tag = prod_card.find('img')
                    image = img_tag['src'] if img_tag and img_tag.has_attr('src') else None
                    price_tag = prod_card.find(class_=lambda x: x and 'price' in x)
                    price = price_tag.get_text(strip=True) if price_tag else None
                    if title:
                        products.append(Product(title=title, url=url, price=price, image=image))
        except Exception:
            pass


    # 2. Fetch homepage for hero products, brand info, social, contact, etc.
    try:
        home_resp = requests.get(website_url, timeout=10, headers=headers)
        if home_resp.status_code != 200:
            return None
        soup = BeautifulSoup(home_resp.text, 'html.parser')
        # Brand name
        brand_name = soup.title.string.strip() if soup.title else None
        # About/brand text
        about = None
        about_tag = soup.find('meta', {'name': 'description'})
        if about_tag:
            about = about_tag.get('content')
        # Hero products: look for product cards/links on homepage
        hero_products = []
        for a in soup.find_all('a', href=True):
            if '/products/' in a['href']:
                title = a.get_text(strip=True)
                if title:
                    hero_products.append(Product(title=title, url=urljoin(website_url, a['href'])))
        # Social handles
        social_handles = []
        for a in soup.find_all('a', href=True):
            href = a['href']
            if any(x in href for x in ['instagram.com', 'facebook.com', 'tiktok.com', 'twitter.com', 'youtube.com']):
                platform = href.split('//')[1].split('.')[0].capitalize()
                social_handles.append(SocialHandle(platform=platform, url=href))
        # Contact info
        contact_info = ContactInfo()
        for a in soup.find_all('a', href=True):
            if 'mailto:' in a['href']:
                contact_info.emails.append(a['href'].replace('mailto:', ''))
            if 'tel:' in a['href']:
                contact_info.phones.append(a['href'].replace('tel:', ''))
        # Important links
        important_links = {}
        for a in soup.find_all('a', href=True):
            text = a.get_text(strip=True).lower()
            if any(x in text for x in ['contact', 'order', 'blog', 'faq', 'track']):
                important_links[text] = urljoin(website_url, a['href'])
    except Exception:
        return None

    # 3. Policies (privacy, return, refund)
    policies = []
    for policy_type in ['privacy', 'return', 'refund']:
        try:
            policy_url = urljoin(website_url, f'/{policy_type}-policy')
            resp = requests.get(policy_url, timeout=10)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'html.parser')
                content = soup.get_text(separator=' ', strip=True)
                policies.append(Policy(type=policy_type, url=policy_url, content=content[:1000]))
        except Exception:
            continue

    # 4. FAQs (try /pages/faq or /faq)
    faqs = []
    for faq_path in ['/pages/faq', '/faq']:
        try:
            faq_url = urljoin(website_url, faq_path)
            resp = requests.get(faq_url, timeout=10)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'html.parser')
                for q in soup.find_all(['h2', 'h3', 'strong']):
                    question = q.get_text(strip=True)
                    answer = ''
                    next_sib = q.find_next_sibling()
                    if next_sib:
                        answer = next_sib.get_text(strip=True)
                    if question and answer:
                        faqs.append(FAQ(question=question, answer=answer))
        except Exception:
            continue

    return BrandContext(
        brand_name=brand_name,
        about=about,
        product_catalog=products,
        hero_products=hero_products,
        policies=policies,
        faqs=faqs,
        social_handles=social_handles,
        contact_info=contact_info,
        important_links=important_links
    )
