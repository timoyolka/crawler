import time
from typing import Any, Literal
import requests
from bs4 import BeautifulSoup, Tag

HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]

DEFAULT_USER_AGENT = "LearningCrawler/0.1 (+mailto:timoyolka@proton.me)"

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
    response: requests.Response = fetch(session, url, method=method, timeout=timeout, **kwargs)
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

    
    
