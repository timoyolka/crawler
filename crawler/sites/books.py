from typing import Any

from urllib.parse import urljoin
from bs4 import Tag

from crawler.site_config import SiteConfig


URL = "https://books.toscrape.com/catalogue/page-1.html"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def parse_book(book: Tag, page_url: str) -> dict[str, Any ] | None:
    """Turn one book's <article class="product_pod"> into a row.

    Args:
        book: The <article> tag for one book on a listing page.
        page_url: The URL of the page the book was found on, used to
            turn the book's relative link into a full URL.

    Returns:
        A dict with title, price, rating, availability and url,
        or None if the book has no title link.
    """

    link = book.select_one("h3 a")
    if link is None:
        return None

    price_text = book.select_one(".price_color").get_text(strip=True)
    rating_word = book.select_one("p.star-rating")["class"][1]
    
    return {
        "name" : link["title"],
        "price" : float(price_text.replace("£", "")),
        "rating" : RATINGS.get(rating_word, 0),
        "availability" : book.select_one("p.availability").get_text(strip=True),
        "url" : urljoin(page_url, link["href"])
    }

BOOKS = SiteConfig("Books", URL, "article.product_pod", "li.next a", parse_book)
