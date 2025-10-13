import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com"
page_count = 50
session = requests.Session()


def get_page_books(url: str) -> tuple[list[dict[str, str | float]], str]:
    response = session.get(url)
    html = response.text
    soup = BeautifulSoup(html, "html.parser")
    selector = "h3 > a"
    book_tags = soup.select(selector)

    book_informations = []
    for tag in book_tags:
        link = tag["href"]
        if link.startswith("catalogue/"):
            book_page = f"{BASE_URL}/{link}"
        else:
            book_page = f"{BASE_URL}/catalogue/{link}"

        response = session.get(book_page)
        book_html = response.text
        book_soup = BeautifulSoup(book_html, "html.parser")

        title_selector = "div > h1"
        price_selector = "p.price_color"
        description_selector = "article > p"

        try:
            title: str = book_soup.select_one(title_selector).text
            price: str = book_soup.select_one(price_selector).text
            description: str = book_soup.select_one(description_selector).text

            book_informations.append({
                "title": title,
                "price": float(price.strip("Â£")),
                "description": description,
            })
        except Exception as e:
            print(f"Error processing book at {book_page}")
            raise e

    next_page = soup.select_one("li.next > a")
    next_url = ""
    if next_page:
        next_link = next_page["href"]
        next_url = f"{BASE_URL}/{next_link}"

    return book_informations, next_url


if __name__ == "__main__":
    data = []
    books, next_url = get_page_books(BASE_URL)
    data.extend(books)

    for _ in range(page_count - 1):
        if not next_url:
            break
        books, next_url = get_page_books(next_url)
        data.extend(books)

    print(f"{len(data) = }")
