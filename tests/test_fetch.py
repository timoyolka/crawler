import time

from crawler.fetch import make_session, get_soup, fetch, get_json, wait_politely, DEFAULT_USER_AGENT
from crawler.sites.quotes import next_quotes_url

URL_1 ="https://books.toscrape.com/catalogue/page-1.html"

URL_2 ="https://quotes.toscrape.com/"

URL_API = "https://quotes.toscrape.com/api/quotes?page=1"

def main():
    with make_session() as session:
        soup_1 = get_soup(session, URL_1)
        current_time = time.monotonic()
        
        for _ in range(3):
            start = time.monotonic()
            current_time = wait_politely(current_time, 1.0)
            duration = time.monotonic() - start
            assert 0.9 < duration < 1.2, duration
        
        soup_2 = get_soup(session, URL_2)

        title_1 = soup_1.title.get_text(strip=True)
        title_2 = soup_2.title.get_text(strip=True)

        assert "Books to Scrape" in title_1, f"unexpected title: {title_1!r}"
        assert "Quotes to Scrape" in title_2, f"unexpected title: {title_2!r}"

        response = fetch(session, "https://httpbin.org/headers")
        sent_agent  = response.json()["headers"]["User-Agent"]
        print(sent_agent)
        assert sent_agent == DEFAULT_USER_AGENT, sent_agent

        current_time = time.monotonic()
        url_api = URL_API
        while url_api is not None:
            current_time = wait_politely(current_time, 1.0)
            json_data = get_json(session, url_api)
            url_api = next_quotes_url(json_data, url_api)
                                 
                                
        assert json_data["page"] == 10
        


if __name__ == "__main__":
    main()

        


