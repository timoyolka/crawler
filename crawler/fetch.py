import time
from typing import Any, Literal
import requests
import logging

from bs4 import BeautifulSoup, Tag

HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]
RETRYABLE_STATUS = {429, 500, 502, 503, 504}
DEFAULT_USER_AGENT = "LearningCrawler/0.1 (+mailto:timoyolka@proton.me)"
logger = logging.getLogger(__name__)

#TODO(M6): attach retry adapter
def make_session(user_agent: str = DEFAULT_USER_AGENT) -> requests.Session:
    """Create a requests session with the crawler's default headers.

    Args:
             user_agent: The User-Agent header sent with every request made with this session.
    Defaults to DEFAULT_USER_AGENT.

    Return:
           A new requests.Session. Use it in a "with" context manager so the connections are closed when you're done."""
    
    session = requests.Session()
    session.headers["User-Agent"] = user_agent
    return session

def fetch(
    session: requests.Session,
    url: str,
    *,
    method: HttpMethod = "GET",
    timeout: float | tuple[float, float] = 10.0,
    **kwargs: Any,
) -> requests.Response:
    """Send an HTTP request and return the response.

    A thin wrapper around ``session.request`` that adds three things:
    a default timeout, an exception on 4xx/5xx responses, and a fix for
    pages whose server does not declare a character encoding.

    Args:
        session: The session to send the request with. Its headers, cookies
            and open connections are shared by every request made with it.
        url: The full address to request.
        method: The HTTP method. Keyword-only. Defaults to ``"GET"``.
        timeout: Maximum seconds to wait for the server, either one number
            for both connecting and reading, or a ``(connect, read)`` tuple.
            Keyword-only. Defaults to 10 seconds; ``requests`` itself would
            otherwise wait forever.
        **kwargs: Any other option ``session.request`` accepts, passed
            through unchanged. The common ones:
            ``params`` (dict) query string, e.g. ``{"page": 2}`` -> ``?page=2``;
            ``data`` (dict | str | bytes) form fields or raw body;
            ``json`` (Any) body sent as JSON;
            ``headers`` (dict) extra headers for this request only;
            ``cookies`` (dict) extra cookies for this request only;
            ``allow_redirects`` (bool) follow 3xx redirects, default True;
            ``stream`` (bool) defer downloading the body, default False.

    Return:
        The ``requests.Response``. Its ``.text`` is decoded with the
        server's declared encoding, or with a detected one if the server
        declared none.

    Raises:
        requests.HTTPError: The server answered with a 4xx or 5xx status.
        requests.Timeout: The server did not respond within ``timeout``.
        requests.ConnectionError: The server could not be reached.

    Example:
        >>> with requests.Session() as s:
        ...     r = fetch(s, "https://books.toscrape.com/")
        ...     r = fetch(s, "https://httpbin.org/post", method="POST", json={"a": 1})
    """
    response = session.request(method, url, timeout=timeout, **kwargs)
    response.raise_for_status()

    declared_charset: bool = "charset" in response.headers.get("Content-Type", "").lower()
    if not declared_charset and not kwargs.get("stream", False):
        response.encoding = response.apparent_encoding

    return response

def get_soup(session: requests.Session,
    url: str,
    *,
    method: HttpMethod = "GET",
    timeout: float | tuple[float, float] = 10.0,
    **kwargs: Any,) -> BeautifulSoup:
    """
    Fetch a page and parse it into a BeautifulSoup tree,
    takes the same arguments as fetch()
    """
    response: requests.Response = fetch_with_retry(session, url, method=method, timeout=timeout, **kwargs)
    soup: BeautifulSoup = BeautifulSoup(response.text, "lxml")
    return soup

def wait_politely(last_request: float, delay: float) -> float:
    """Sleep until at least `delay` seconds have passed since `last_request`.

    Args:
        last_request: The time.monotonic() value of the previous request,
            or 0.0 if there was none.
        delay: The minimum number of seconds between requests.

    Returns:
        The current time.monotonic() value, to pass in next time.
    """
    current_time: float = time.monotonic()
    elapsed: float = current_time - last_request
    if elapsed < delay:
       time.sleep(delay - elapsed)
    return time.monotonic()

def fetch_with_retry(
    session: requests.Session,
    url: str,
    *,
    attempts: int = 3,
    method: HttpMethod = "GET",
    timeout: float | tuple[float, float] = 10.0,
    **kwargs: Any,
) -> requests.Response:
    """Send an HTTP request with retries and return the response.

    A thin wrapper around fetch(...), handles error that may occur while crawling a site.
    Errors and status 429/5xx are retried, with doubling from 1 second, or the server's Retry-After when given.
    Other errors(like 404) are raised immediately.
    

    Args:
        session: The session to send the request with. Its headers, cookies
            and open connections are shared by every request made with it.
        url: The full address to request.
        attempts: Total number of tries, including the first. Defaults to 3. Must be at least 1.
        method: The HTTP method. Keyword-only. Defaults to ``"GET"``.
        timeout: Maximum seconds to wait for the server, either one number
            for both connecting and reading, or a ``(connect, read)`` tuple.
            Keyword-only. Defaults to 10 seconds; ``requests`` itself would
            otherwise wait forever.
        **kwargs: Passed through to fetch()

    Returns:
        The ``requests.Response``. Its ``.text`` is decoded with the
        server's declared encoding, or with a detected one if the server
        declared none.

    Raises:
        ValueError: ``attempts`` is less than 1.
        requests.HTTPError: The server answered with a 4xx or 5xx status.
        requests.Timeout: The server did not respond within ``timeout``.
        requests.ConnectionError: The server could not be reached.
    """
    if attempts < 1:
        raise ValueError(f"Attempts must be at least 1. Got {attempts}.")
    
    backoff_wait: float = 1.0
    last_error = None
    for attempt in range(attempts):
        retry_after = None
        try:
            return fetch(session, url, method=method, timeout=timeout, **kwargs)
        
        except (requests.Timeout, requests.ConnectionError) as error:
            last_error = error
            if attempt == attempts - 1:
                raise
            
        except requests.HTTPError as error:
            last_error = error
            retry_after = error.response.headers.get("Retry-After")
            status = error.response.status_code
            if (status not in RETRYABLE_STATUS) or (attempt == attempts - 1):
                raise 

        try:
            wait = float(retry_after) if retry_after is not None else backoff_wait
        except ValueError:
            wait = backoff_wait
        logger.warning("Attempt %d/%d for %s failed: %s. Retrying in %.1fs", attempt + 1, attempts, url, last_error, wait)
        time.sleep(wait)
        backoff_wait *= 2
            
def get_json(session: requests.Session,
    url: str,
    *,
    method: HttpMethod = "GET",
    timeout: float | tuple[float, float] = 10.0,
    **kwargs: Any,) -> dict[str, Any]:
    """
    Fetch a URL and return its JSON body as Python data.
    Takes the same arguments as fetch().

    Raises:
        requests.JSONDecodeError: The response body is not valid JSON.
    
    """
    return fetch_with_retry(session, url, method=method, timeout=timeout, **kwargs).json()
