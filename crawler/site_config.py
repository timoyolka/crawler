from dataclasses import dataclass
from collections.abc import Callable
from typing import Any

from bs4 import Tag

@dataclass(frozen=True)
class SiteConfig:
    """Data class to hold the instructions of crawling a site.
    
    Passed to crawl as crawling instructions
    
    Attributes:
        name: Name of the site
        start_url: The first page where the crawl starts
        item_selector: Rule for the query to find the crawlers target, passed to soup.select()
        next_selector: Rule for the query to find the next page link, passed to soup.select_one()
        parse_item: Called as parse_item(tag, page_url) for each element
            matched by item_selector. Returns the element as a dictionary or None to skip it.
    """
    name: str
    start_url: str
    item_selector: str
    next_selector: str
    parse_item: Callable[[Tag, str], dict[str, Any] | None]

