from dataclasses import dataclass
from collections.abc import Callable
from typing import Any, Literal

from bs4 import Tag

@dataclass(frozen=True)
class SiteConfig:
    """Data class to hold the instructions of crawling a site.
    
    Passed to crawl as crawling instructions
    
    Attributes:
        name: Name of the site
    
        start_url: The first page where the crawl starts.
            Changes its meaning at mode: "api"- it becomes the first api address.
    
        item_selector: mode: "html" - Rule for the query to find the crawlers target, passed to soup.select().
            mode: "js", the same as for "html", it is also what Playwright waits for before taking the html.
           mode: "api" - not used, there is no html to select from
    
        next_selector: mode: "html" - Rule for the query to find the next page link, passed to soup.select_one().
            mode: "js" - same as "html".
            mode: "api" - not used; the next page comes from next_url.
    
        parse_item: mode: "html": Called as parse_item(tag, page_url) for each element matched by item_selector.
            Returns the element as a dictionary or None to skip it.
            mode: "js" - same as "html".
            mode: "api" - gets (item_dict, page_url), one entry from the JSON list.
    
        mode: How pages are fetched. One of "html" (default), "js" or "api".
            "html": the items are in the page source, fetched with requests.
            "js": the items are added by JavaScript after load, so the page is rendered in a browser first.
            "api": start_url is a JSON API, and parse_item receives one item as a dict instead of a Tag.
    """
    name: str
    start_url: str
    item_selector: str
    next_selector: str
    parse_item: Callable[[Tag, str], dict[str, Any] | None]
    mode: Literal["html", "js", "api"] = "html"

