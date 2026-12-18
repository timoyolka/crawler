from typing import Any
from urllib.parse import urljoin

from bs4 import Tag

from crawler.site_config import SiteConfig


URL = "https://quotes.toscrape.com/"

def parse_quote(quote: Tag, page_url: str) -> dict[str, Any] | None:
    link = quote.select_one("span.text")
    if link is None:
        return None
    
    quote_text: str = quote.select_one("span.text").get_text(strip=True).strip("“”")
    author: str = quote.select_one("small.author").get_text(strip=True)
    about_url: str = urljoin(page_url, quote.select_one("span a")["href"])
    tags: list[Tag] = quote.select("div.tags a.tag")

    tags_text = []

    for tag in tags:
        tags_text.append(tag.get_text(strip=True))

    return {
        "quote" : quote_text,
        "author" : author,
        "about_url" : about_url,
        "tags" : ", ".join(tags_text)
    }
    
QUOTES = SiteConfig("quotes", URL, item_selector="div.quote", next_selector="li.next a", parse_item=parse_quote)
