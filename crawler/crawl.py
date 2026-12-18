from collections.abc import Callable    #Standard Library
from urllib.parse import urljoin

import requests         #Third Party

from bs4 import Tag

from crawler.fetch import get_soup, wait_politely       #Project
from crawler.site_config import SiteConfig


def crawl(
        session: requests.Session,
        site_config: SiteConfig,
        *,
        limit: int | None = None,
        delay: float = 1.0,
) -> list[dict]:
    """Follow next-page links from start_url and collect parsed items.

    Args:
        session: The session to send requests with. Its headers and
            connections are shared by every page fetched.
    
        site_config: The dataclass that contains crawl instructions
    
        limit: Stop after collecting this many items. None means no limit.
    
      delay: Minimum seconds between requests.

    Returns:
        The parsed items in page order, at most `limit` of them.
    """
    parsed_items: list[dict] = []
    url = site_config.start_url

    last_request = 0.0
    
    while url is not None:
        last_request = wait_politely(last_request, delay)
        soup = get_soup(session, url)

        
        selected_items = soup.select(site_config.item_selector)

        for item in selected_items:
            parsed_item = site_config.parse_item(item, url)
            if parsed_item is not None:
                parsed_items.append(parsed_item)

        if (limit is not None) and (len(parsed_items) >= limit):
            break

        next_link = soup.select_one(site_config.next_selector)
        if next_link is None:
            url = None
        else:
            href = next_link["href"]
            url = urljoin(url, href)
            

    return parsed_items[:limit]
        
             
    
