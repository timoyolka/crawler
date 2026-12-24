from typing import Any

from urllib.parse import urljoin
from bs4 import Tag

from crawler.site_config import SiteConfig


URL = "https://books.toscrape.com/catalogue/page-1.html"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def parse_book(book: Tag, page_url: str) -> dict[str, Any] | None:
    """Turn one book's <article class="product_pod"> into a row.

    Args:
        book: The <article> tag for one book on a listing page.
        page_url: The URL of the page the book was found on, used to
            turn the book's relative link into a full URL.

    Returns:
        A dict with title, price, rating, availability and url,
        or None if the book has no title link.
    """

    link: Tag = book.select_one("h3 a")
    if link is None:
        return None
    price_tag: Tag = book.select_one(".price_color")
    rating_tag: Tag = book.select_one("p.star-rating")
    availability_tag: Tag = book.select_one("p.availability")
    
    price_text: str | None = (price_tag.get_text(strip=True)
                              if price_tag is not None
                              else None)
    rating_word: str | None = (rating_tag["class"][1]
                               if rating_tag is not None
                               else None)
    availability_text: str | None = (availability_tag.get_text(strip=True)
                                     if availability_tag is not None
                                     else None)
    price_float: float | None = (float(price_text.replace("£", ""))
                                 if price_text is not None
                                 else None)
    
    
    return {
        "title" : link["title"],
        "price" : price_float,
        "rating" : RATINGS.get(rating_word),
        "availability" : availability_text,
        "url" : urljoin(page_url, link["href"])
    }

BOOKS = SiteConfig("Books", URL, parse_item=parse_book, item_selector="article.product_pod", next_selector="li.next a")
