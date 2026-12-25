from typing import Any
from urllib.parse import urljoin

from bs4 import Tag

from crawler.site_config import SiteConfig


URL = "https://quotes.toscrape.com/"

URL_JS = "https://quotes.toscrape.com/js/"

URL_API = "https://quotes.toscrape.com/api/quotes?page=1"

def parse_quote(quote: Tag, page_url: str) -> dict[str, Any] | None:
    quote_tag: Tag | None= quote.select_one("span.text")
    if quote_tag is None:
        return None

    author_tag: Tag | None = quote.select_one("small.author")
    about_tag: Tag | None = quote.select_one("span a")
    
    quote_text: str | None= quote_tag.get_text(strip=True).strip("“”") if quote_tag is not None else None
    author_text: str | None= author_tag.get_text(strip=True) if author_tag is not None else None
    about_url: str | None = (urljoin(page_url, about_tag["href"])
                             if about_tag is not None
                             else None)
    
    tags: list[Tag] = quote.select("div.tags a.tag")

    tags_text = []

    for tag in tags:
        tags_text.append(tag.get_text(strip=True))

    return {
        "quote" : quote_text,
        "author" : author_text,
        "about_url" : about_url,
        "tags" : ", ".join(tags_text)
    }

def parse_quote_api(quote: dict[str, Any], page_url: str) -> dict[str, Any] | None:
    """Turn one quote from the JSON API into a row,
    with the same keys as parse_quote.
    """
    return {
        "quote": quote["text"].strip("“”"),
        "author": quote["author"]["name"],
        "about_url": urljoin(page_url, f"/author/{quote['author']['slug']}"),
        "tags": ", ".join(quote["tags"])
    }

def next_quotes_url(data: dict[str, Any], current_url: str) -> str | None:
    """
    Return the URL of the next API page, or None on the last page.
    """
    if not data["has_next"]:
        return None

    page: int = data["page"] + 1
    next_page: str = f"?page={page}"
    return urljoin(current_url, next_page)
    
QUOTES = SiteConfig("quotes", URL, item_selector="div.quote", next_selector="li.next a", parse_item=parse_quote)

QUOTES_JS = SiteConfig("quotes_js", URL_JS, item_selector="div.quote", next_selector="li.next a", parse_item=parse_quote, mode="js")

QUOTES_API = SiteConfig("quotes_api", URL_API, parse_item=parse_quote_api, mode="api", items_key="quotes", next_url=next_quotes_url)

