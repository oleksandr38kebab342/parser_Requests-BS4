"""Парсити сторінку товару Brain, вивести дані та зберегти через Django ORM."""
from load_django import *  # noqa: F401,F403
from parser_app.models import Product

import json
import logging
import re
from decimal import Decimal
from typing import Dict, Iterable, List, Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

TARGET_URL = "https://brain.com.ua/ukr/Mobilniy_telefon_Apple_iPhone_16_Pro_Max_256GB_Black_Titanium-p1145443.html"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
}


def json_default(value):
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(f"Тип {type(value)} не підлягає серіалізації")


def fetch_html(url: str) -> str:
    response = requests.get(url, headers=HEADERS, timeout=60)
    response.raise_for_status()
    return response.text


def parse_price(text: Optional[str]) -> Optional[Decimal]:
    if not text:
        return None
    cleaned = re.sub(r"[^\d.,]", "", text).replace("\xa0", "").replace(" ", "")
    cleaned = cleaned.replace(",", ".")
    try:
        return Decimal(cleaned)
    except Exception:
        return None


def extract_json_ld_products(soup: BeautifulSoup) -> List[Dict]:
    """Витягти Product об'єкти з JSON-LD скриптів."""
    products: List[Dict] = []
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        payload_raw = script.string or script.text
        if not payload_raw:
            continue
        try:
            payload = json.loads(payload_raw)
        except json.JSONDecodeError:
            continue
        items: Iterable = payload if isinstance(payload, list) else [payload]
        for item in items:
            if isinstance(item, dict) and item.get("@type") == "Product":
                products.append(item)
    return products


def parse_characteristics(soup: BeautifulSoup) -> Dict[str, str]:
    """Розібрати характеристики товару зі сторінки."""
    characteristics: Dict[str, str] = {}
    container = soup.find(id="br-characteristics")
    if not container:
        return characteristics
    for row in container.find_all("div"):
        spans = row.find_all("span")
        if len(spans) < 2:
            continue
        key = spans[0].get_text(strip=True)
        value = spans[1].get_text(" ", strip=True)
        if key:
            characteristics[key] = value
    return characteristics


def extract_images(soup: BeautifulSoup, url: str) -> List[str]:
    """Витягти та нормалізувати посилання на фотографії товару."""
    images = set()
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if not src:
            continue
        if "opt.brain.com.ua" not in src:
            continue
        # Нормалізуємо до максимальної якості (_main)
        full_size = src.replace("_small", "_main").replace("_big", "_main").replace("_medium", "_main")
        images.add(urljoin(url, full_size))
    return sorted(images)


def extract_color_and_memory(name: str) -> Dict[str, str]:
    """Витягти колір та обсяг пам'яті з назви товару."""
    color = ""
    memory = ""
    if name:
        memory_match = re.search(r"(\d+\s*(?:GB|TB))", name, flags=re.IGNORECASE)
        if memory_match:
            memory = memory_match.group(1).replace(" ", "")
        color_match = re.search(r"(?:GB|TB)\s+([^\(]+?)(?:\s*\(|$)", name)
        if color_match:
            color = color_match.group(1).strip()
    return {"color": color, "memory": memory}


def extract_review_count(soup: BeautifulSoup) -> int:
    """Витягти кількість відгуків зі сторінки."""
    nav = soup.find(id="fast-navigation-block-static")
    if not nav:
        return 0
    link = nav.find("a", string=re.compile("Відгуки|Отзывы", re.IGNORECASE))
    if not link:
        return 0
    match = re.search(r"(\d+)", link.get_text())
    return int(match.group(1)) if match else 0


def extract_prices_from_dom(soup: BeautifulSoup) -> Dict[str, Optional[Decimal]]:
    """Витягти звичайну та акційну ціну зі сторінки."""
    price_regular = None
    price_sale = None

    # Пошук звичайної ціни
    offers = soup.select("span[itemprop='price']")
    for tag in offers:
        if tag.get("content"):
            price_regular = parse_price(tag.get("content"))
            break
        price_regular = parse_price(tag.get_text())
        if price_regular:
            break

    # Пошук акційної ціни
    sale_tag = soup.find("span", attrs={"class": re.compile("price.*(new|action|promo)", re.IGNORECASE)})
    if sale_tag:
        price_sale = parse_price(sale_tag.get_text())

    # Альтернативний пошук старої ціни
    old_tag = soup.find("span", attrs={"class": re.compile("price.*old", re.IGNORECASE)})
    if old_tag and not price_sale:
        price_sale = parse_price(old_tag.get_text())

    return {"price_regular": price_regular, "price_sale": price_sale}


def parse_product(html: str, url: str) -> Dict:
    """Розібрати весь контент сторінки товару та повернути словник даних."""
    soup = BeautifulSoup(html, "html.parser")
    data: Dict = {
        "повна_назва": "",
        "код_товару": "",
        "колір": "",
        "пам'ять": "",
        "виробник": "",
        "ціна_звичайна": None,
        "ціна_акційна": None,
        "кількість_відгуків": 0,
        "діагональ_екрану": "",
        "роздільність_екрану": "",
        "характеристики": {},
        "зображення": [],
        "url_джерела": url,
    }

    # Витягуємо назву з заголовка
    title_tag = soup.find("h1", class_="main-title")
    if title_tag:
        data["повна_назва"] = title_tag.get_text(strip=True)
    
    # Витягуємо код товару - спробуємо різні варіанти селекторів
    product_code_elem = soup.select_one("#product_code span:nth-of-type(2)")
    if product_code_elem:
        data["код_товару"] = product_code_elem.get_text(strip=True)
    
    # Альтернативні способи витягування коду товару
    if not data["код_товару"]:
        product_code_elem = soup.select_one("span[itemprop='sku']")
        if product_code_elem:
            data["код_товару"] = product_code_elem.get_text(strip=True)
    
    if not data["код_товару"]:
        product_code_elem = soup.find("span", attrs={"data-type": "sku"})
        if product_code_elem:
            data["код_товару"] = product_code_elem.get_text(strip=True)

    products = extract_json_ld_products(soup)
    if products:
        product_meta = products[0]
        data["повна_назва"] = data["повна_назва"] or product_meta.get("name", "")
        data["код_товару"] = data["код_товару"] or product_meta.get("sku", "")
        brand = product_meta.get("brand")
        if isinstance(brand, dict):
            data["виробник"] = brand.get("name", "")
        offers = product_meta.get("offers")
        if isinstance(offers, dict):
            data["ціна_звичайна"] = parse_price(str(offers.get("price")))

    color_memory = extract_color_and_memory(data["повна_назва"])
    data["колір"] = color_memory.get("color", "")
    data["пам'ять"] = color_memory.get("memory", "")

    # Витягуємо ціни зі сторінки
    price_data = extract_prices_from_dom(soup)
    data["ціна_звичайна"] = data["ціна_звичайна"] or price_data["price_regular"]
    data["ціна_акційна"] = price_data["price_sale"]

    # Витягуємо кількість відгуків
    data["кількість_відгуків"] = extract_review_count(soup)

    # Витягуємо всі характеристики
    characteristics = parse_characteristics(soup)
    data["характеристики"] = characteristics

    # Шукаємо діагональ, роздільність екрану та артикул у характеристиках
    for key, value in characteristics.items():
        key_lower = key.lower()
        if not data["діагональ_екрану"] and "діагонал" in key_lower:
            data["діагональ_екрану"] = value
        if not data["роздільність_екрану"] and ("роздільн" in key_lower or "разрешен" in key_lower):
            data["роздільність_екрану"] = value
        # Витягуємо артикул як резервний варіант для коду товару
        if not data["код_товару"] and "артикул" in key_lower:
            data["код_товару"] = value

    # Витягуємо всі фотографії
    data["зображення"] = extract_images(soup, url)

    return data


def save_product(data: Dict) -> Product:
    """Зберегти або оновити товар у базі даних."""
    # Отримуємо код товару з українським ключем
    product_code = data.get("код_товару") or data.get("full_name") or data.get("повна_назва")
    
    if not product_code or product_code.strip() == "":
        logger.warning("⚠️  Не знайдено код товару для товару: %s", data.get("повна_назва", "Unknown"))
        return None
    
    obj, _ = Product.objects.update_or_create(
        product_code=product_code,
        defaults={
            "full_name": data.get("повна_назва", "") or data.get("full_name", ""),
            "color": data.get("колір", "") or data.get("color", ""),
            "memory": data.get("пам'ять", "") or data.get("memory", ""),
            "manufacturer": data.get("виробник", "") or data.get("manufacturer", ""),
            "price_regular": data.get("ціна_звичайна") or data.get("price_regular"),
            "price_sale": data.get("ціна_акційна") or data.get("price_sale"),
            "review_count": data.get("кількість_відгуків", 0) or data.get("review_count", 0),
            "screen_diagonal": data.get("діагональ_екрану", "") or data.get("screen_diagonal", ""),
            "screen_resolution": data.get("роздільність_екрану", "") or data.get("screen_resolution", ""),
            "characteristics": data.get("характеристики", {}) or data.get("characteristics", {}),
            "images": data.get("зображення", []) or data.get("images", []),
            "source_url": data.get("url_джерела", "") or data.get("source_url", ""),
        },
    )
    return obj


def main() -> None:
    """Основна функція: завантажити, розібрати та зберегти товар."""
    logger.info("Завантажуємо %s", TARGET_URL)
    html = fetch_html(TARGET_URL)
    product_data = parse_product(html, TARGET_URL)

    print(json.dumps(product_data, ensure_ascii=False, indent=2, default=json_default))
    saved = save_product(product_data)
    logger.info("✅ Товар збережено: %s", saved.product_code)


if __name__ == "__main__":
    main()
