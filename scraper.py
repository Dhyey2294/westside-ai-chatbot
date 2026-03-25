import requests
import json
import time
import os
import re
from bs4 import BeautifulSoup
from tqdm import tqdm
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def get_session():
    session = requests.Session()
    retry = Retry(connect=3, backoff_factor=0.5)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session

def is_size(val):
    val_upper = str(val).upper().strip()
    if any(c.isdigit() for c in val_upper):
        return True
    if val_upper in ["XS", "S", "M", "L", "XL", "XXL", "XXXL", "FREE SIZE", "ONESIZE", "ONE SIZE"]:
        return True
    return False

def infer_gender(tags, title, product_type):
    text = " ".join(tags + [title, product_type]).lower()
    if any(w in text for w in ['men', 'male', 'gents', 'boy']):
        if not any(w in text for w in ['women', 'female', 'ladies', 'girl']):
            return "Men"
    if any(w in text for w in ['women', 'female', 'ladies', 'girl']):
        return "Women"
    if 'kid' in text or 'child' in text:
        return "Kids"
    return "Unisex"

def infer_category(tags, product_type):
    text = " ".join(tags + [product_type]).lower()
    if any(w in text for w in ['shoe', 'footwear', 'sandal', 'sneaker', 'heel', 'flat', 'boot', 'slipper']):
        return "Footwear"
    if any(w in text for w in ['beauty', 'makeup', 'perfume', 'fragrance', 'skincare', 'lip', 'nail', 'body care']):
        return "Beauty"
    if any(w in text for w in ['home', 'bed', 'cushion', 'decor', 'bath', 'mug', 'lamp', 'towel', 'kitchen']):
        return "Home"
    if any(w in text for w in ['bag', 'belt', 'wallet', 'jewellery', 'necklace', 'earring', 'sunglass', 'bracelet', 'ring', 'accessories']):
        return "Accessories"
    return "Apparel"

def clean_tags(tags):
    cleaned = []
    bad_patterns = [
        r'^\d+$',                  # pure numbers like "30", "32"
        r'^\d+\s*-\s*\d+$',        # "501 - 1000"
        r'^rs\.\s*\d+',            # "Rs. 501 - Rs. 1000"
        r'bday_disc',              
        r'fl_\d+',                 # "FL_20-Mar"
        r'new\s*flag',
        r'new\s*in',
        r'view\s*all',
        r'less\s*then',
        r'^ws-.*',
        r'.*westside.*',           # "westside", "westside online"
        r'^0\s*-\s*500$'
    ]
    for tag in tags:
        tag_lower = tag.lower()
        if not any(re.search(pat, tag_lower) for pat in bad_patterns):
            cleaned.append(tag)
    return cleaned

def fetch_description(url, session):
    try:
        r = session.get(url, timeout=10)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, 'lxml')
        desc_div = soup.find('div', class_='product-description') or soup.find('div', class_='rte')
        if desc_div:
            return desc_div.get_text(separator=' ', strip=True)
    except Exception:
        pass
    return ""

def scrape_products():
    print("Scraping products with enhanced schema...")
    base_url = "https://www.westside.com/products.json"
    session = get_session()
    
    page = 1
    all_products = []
    
    with tqdm(desc="Scraping pages") as pbar:
        while True:
            url = f"{base_url}?limit=250&page={page}"
            try:
                response = session.get(url, timeout=15)
                response.raise_for_status()
                data = response.json()
                products = data.get("products", [])
                
                if not products:
                    break
                    
                for p in products:
                    title = p.get("title", "")
                    brand = p.get("vendor", "")
                    if not brand:
                        brand = title.split(" ")[0] if title else "Unknown"
                        
                    raw_tags = p.get("tags", [])
                    cleaned_tags = clean_tags(raw_tags)
                    
                    prod_type = p.get("product_type", "")
                    if not prod_type:
                        prod_type = "Unspecified"
                        
                    gender = infer_gender(raw_tags, title, prod_type)
                    category = infer_category(cleaned_tags, prod_type)
                    
                    desc_html = p.get("body_html", "")
                    description = BeautifulSoup(desc_html, 'lxml').get_text(separator=' ', strip=True) if desc_html else ""
                    
                    prod_url = f"https://www.westside.com/products/{p.get('handle')}"
                    if not description:
                        description = fetch_description(prod_url, session)
                        
                    variants_out = []
                    prices = []
                    compare_prices = []
                    
                    for v in p.get("variants", []):
                        opt1 = str(v.get("option1") or "").strip()
                        opt2 = str(v.get("option2") or "").strip()
                        
                        if is_size(opt1) and not is_size(opt2):
                            size = opt1
                            color = opt2
                        elif is_size(opt2) and not is_size(opt1):
                            size = opt2
                            color = opt1
                        else:
                            # Default fallback based on Westside standard
                            color = opt1
                            size = opt2
                            
                        avail = v.get("available", False)
                            
                        price_str = v.get("price")
                        camp_val = v.get("compare_at_price")
                        
                        if price_str:
                            prices.append(float(price_str))
                        if camp_val:
                            try:
                                compare_prices.append(float(camp_val))
                            except Exception:
                                pass
                                
                        variants_out.append({
                            "size": size,
                            "color": color,
                            "available": avail
                        })
                        
                    price = min(prices) if prices else 0
                    original_price = max(compare_prices) if compare_prices else price
                    
                    if original_price and price and original_price > price:
                        discount = f"{round((original_price - price) / original_price * 100)}% off"
                    else:
                        discount = ""
                        
                    availability = any(v.get("available", False) for v in variants_out)
                        
                    images = []
                    for img in p.get("images", []):
                        src = img.get("src")
                        if src:
                            if src.startswith("//"):
                                src = "https:" + src
                            elif not src.startswith("http"):
                                src = "https://" + src
                            images.append(src)
                    
                    cleaned = {
                        "id": p.get("id"),
                        "title": title,
                        "brand": brand,
                        "product_type": prod_type,
                        "category": category,
                        "gender": gender,
                        "url": prod_url,
                        "description": description,
                        "price": int(price) if price.is_integer() else price,
                        "original_price": int(original_price) if original_price.is_integer() else original_price,
                        "discount": discount,
                        "currency": "INR",
                        "availability": availability,
                        "images": images,
                        "variants": variants_out,
                        "tags": cleaned_tags
                    }
                    all_products.append(cleaned)
                    
                page += 1
                pbar.update(1)
                time.sleep(0.5)
            except Exception as e:
                print(f"Error on page {page}: {e}")
                break
                
    # Create RAG strings
    rag_data = []
    
    for prod in all_products:
        sizes = list(set([str(v["size"]) for v in prod["variants"] if v["size"]]))
        colors = list(set([str(v["color"]) for v in prod["variants"] if v["color"]]))
        
        price_str = f"₹{prod['price']}"
        if prod.get("discount"):
            price_str += f" (MRP ₹{prod['original_price']}, {prod['discount']})"
            
        rag_parts = [
            f"{prod['title']} | {prod['gender']}'s {prod['category']}",
            f"Brand: {prod['brand']}",
            f"Price: {price_str}"
        ]
        if sizes:
            rag_parts.append(f"Available in sizes: {', '.join(sizes)}")
        if colors:
            rag_parts.append(f"Color: {', '.join(colors)}")
            
        tag_str = ", ".join(prod["tags"])
        if tag_str:
            rag_parts.append(tag_str)
            
        rag_parts.append(f"Description: {prod['description']}")
        
        rag_data.append(" | ".join(rag_parts))

    with open("data/products.json", "w", encoding="utf-8") as f:
        json.dump(all_products, f, indent=2, ensure_ascii=False)
        
    with open("data/products_for_rag.json", "w", encoding="utf-8") as f:
        json.dump(rag_data, f, indent=2, ensure_ascii=False)
        
    print("\n\n--- Summary ---")
    print(f"Total products: {len(all_products)}")
    print(f"Products with discount > 0%: {sum(1 for p in all_products if p.get('discount'))}")
    print(f"Products where availability = True: {sum(1 for p in all_products if p.get('availability'))}")
    print("\nSample of 2 products:")
    for smp in all_products[:2]:
        print(f"  Title: {smp['title']}")
        print(f"  Price: {smp['price']} (Org: {smp['original_price']}, {smp['discount']})")
        print(f"  Variants (first 2): {smp['variants'][:2]}\n")

def scrape_policy(url, filename, session):
    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'lxml')
        
        main_content = soup.find('div', class_='rte') or soup.find('main')
        text = ""
        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        if not text:
            text = soup.get_text(separator='\n', strip=True)
            
        with open(f"data/{filename}", "w", encoding="utf-8") as f:
            f.write(text)
    except Exception as e:
        print(f"Error scraping {url}: {e}")

def main():
    os.makedirs("data", exist_ok=True)
    scrape_products()
    
    session = get_session()
    policies = [
        ("https://www.westside.com/policies/shipping-policy", "shipping_policy.txt"),
        ("https://www.westside.com/policies/refund-policy", "refund_policy.txt"),
        ("https://www.westside.com/policies/privacy-policy", "privacy_policy.txt"),
        ("https://www.westside.com/policies/terms-of-service", "terms_of_service.txt"),
        ("https://www.westside.com/pages/about-us", "about_us.txt"),
        ("https://www.westside.com/pages/contact", "contact_us.txt")
    ]
    
    print("Updating policies...")
    for url, filename in policies:
        scrape_policy(url, filename, session)
        time.sleep(0.5)
        
    print("\nChecking tracking sizes:")
    for url, filename in policies:
        filepath = f"data/{filename}"
        if os.path.exists(filepath):
            sz = os.path.getsize(filepath)
            print(f"  {filename}: {sz} bytes")
        else:
            print(f"  {filename}: Missing!")
        
if __name__ == "__main__":
    main()
