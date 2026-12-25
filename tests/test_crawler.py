from dataclasses import replace
from typing import Any

from bs4 import Tag

from crawler.crawl import crawl
from crawler.fetch import make_session
from crawler.sites.books import parse_book, BOOKS
from crawler.sites.quotes import parse_quote, QUOTES, QUOTES_JS, QUOTES_API
    
def main():
    limit: int = 25

    pages_seen: set[str] = set()
    def check(book: Tag, page_url: str) -> dict[str, Any]:
        pages_seen.add(page_url)
        return parse_book(book, page_url)


    #Test with books to scrape
    with make_session() as session:
        # check 1: full crawl
        all_books = crawl(session, BOOKS, delay=0.2)
        assert len(all_books) == 1000

        test_config = replace(BOOKS, parse_item=check)
        # checks 2 and 3: limit
        data = crawl(session, test_config, limit=limit, delay=0.2)
        assert len(data) == 25
        assert len(pages_seen) == 2
        

        #Test with quotes to scrape
    with make_session() as session:
        all_quotes = crawl(session, QUOTES, delay=0.2)
        assert len(all_quotes) == 100

        js_quotes = crawl(session, QUOTES_JS, delay=0.2)
        assert len(js_quotes) == 100

        api_quotes_limited = crawl(session, QUOTES_API, limit=5, delay=0.2)
        assert len(api_quotes_limited) == 5

        all_api_quotes = crawl(session, QUOTES_API, delay=0.2)
        assert all_api_quotes == all_quotes
if __name__ == "__main__":
    main()
