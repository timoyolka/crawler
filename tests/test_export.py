from crawler.export import save

def main():
    rows = [{"title": "A", "price": 10.5}, {"title": "B", "price": 3.0}]
    for name in ("check.csv", "check.xlsx", "check.json"):
        save(rows, name, sort_by="price")
    save([], "empty.csv")


if __name__ == "__main__":
    main()
