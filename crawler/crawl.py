from collections.abc import Callable    #Standard Library
from urllib.parse import urljoin
from functools import partial
from typing import Any

import requests         #Third Party

from bs4 import BeautifulSoup, Tag

from crawler.fetch import get_soup, get_json, wait_politely       #Project
from crawler.site_config import SiteConfig
from crawler.browser import open_browser, get_rendered_soup

def _crawl_api(get_data: Callable[[str], dict[str, Any]],
               site_config: SiteConfig,
               *, limit: int | None = None,
               delay: float = 1.0) -> list[dict]:
    """Follow the API's pages and collect parsed items,
        using get_data to turn each URL into a dict.
    """
    parsed_items: list[dict] = []
    url = site_config.start_url

    last_request = 0.0

    while url is not None:
        last_request = wait_politely(last_request, delay)
        data = get_data(url)

        for item in data[site_config.items_key]:
            parsed_item = site_config.parse_item(item, url)
            if parsed_item is not None:
                parsed_items.append(parsed_item)

        if (limit is not None) and (len(parsed_items) >= limit):
            break
        
        url = site_config.next_url(data, url)
    
    return parsed_items[:limit]


def _crawl_pages(get_page: Callable[[str], BeautifulSoup]
                 , site_config: SiteConfig,
                 *, limit: int | None = None,
                 delay: float = 1.0,) -> list[dict]:
    """Follow next-page links and collect parsed items,
    using get_page to turn each URL into a soup.
    """
    parsed_items: list[dict] = []
    url = site_config.start_url

    last_request = 0.0
    
    while url is not None:
        last_request = wait_politely(last_request, delay)
        soup = get_page(url)
        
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

def crawl(
        session: requests.Session,
        site_config: SiteConfig,
        *,
        limit: int | None = None,
        delay: float = 1.0,
) -> list[dict]:
    """Crawl a site from start_url and collect parsed items.

    The way pages are fetched depends on site_config.mode:
    "html", "js" or "api".

    Args:
        session: The session to send requests with. Its headers and
            connections are shared by every page fetched.
    
        site_config: The dataclass that contains crawl instructions
    
        limit: Stop after collecting this many items. None means no limit.
    
      delay: Minimum seconds between requests.

    Returns:
        The parsed items in page order, at most `limit` of them.
    """
    if site_config.mode == "js":
        with open_browser() as page:
            get_page = partial(get_rendered_soup, page, wait_selector=site_config.item_selector)
            return _crawl_pages(get_page, site_config, limit=limit, delay=delay)

    if site_config.mode == "api":
        get_data = partial(get_json, session)
        return _crawl_api(get_data, site_config, limit=limit, delay=delay)

    get_page = partial(get_soup, session)
    return _crawl_pages(get_page, site_config, limit=limit, delay=delay)
