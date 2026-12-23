from collections.abc import Iterator
from contextlib import contextmanager

from crawler.fetch import  DEFAULT_USER_AGENT

from playwright.sync_api import sync_playwright, Browser, BrowserContext, Locator, Page
from bs4 import BeautifulSoup

@contextmanager
def open_browser(user_agent: str = DEFAULT_USER_AGENT) -> Iterator[Page]:
    """
    Open a headless Chromium browser and yield a page to use.
    
    Use it in a "with" block.
    The browser is closed when the block ends,
    even after an error, so don't use the page outside it.

    Args:
        user_agent: The User-Agent header sent with every request.
    Defaults to DEFAULT_USER_AGENT.

    Yields:
        A new Playwright page, shared by the whole crawl.
    """
    with sync_playwright() as p:
        browser: Browser = p.chromium.launch(headless=True)
        try:
            context: BrowserContext = browser.new_context(user_agent=user_agent)
            yield context.new_page()
        finally:
            browser.close()
        

def get_rendered_soup(page: Page, url: str, wait_selector: str) -> BeautifulSoup:
    """
    Loads a page in the browser, for the its javascript, and returns the soup of the whole page.
    Args:
        page: The open page from the browser.
        url: The address.
        wait_selector: Is the css selector of the element that shows that the page is ready.
    Returns:
        The whole page as a soup object.
    Raises:
        playwright.sync_api.TimeoutError:
            The page didn't load, or nothing matched wait_select or, in time.
            This is not Python's built-in TimeoutError.
    """
    page.goto(url)
    locator: Locator = page.locator(wait_selector).first
    locator.wait_for()      
    return BeautifulSoup(page.content(), "lxml")
