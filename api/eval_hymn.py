from bs4 import BeautifulSoup


def evaluate():
    print("=== INDEX PAGE ===")
    with open("test_index.html") as f:
        soup = BeautifulSoup(f, "html.parser")

    pager = soup.select_one(".pager-next a")
    print("Next page:", pager["href"] if pager else "None")

    links = set()
    for a in soup.select('a[href*="/hymn/EH1982"]'):
        links.add(a["href"])
    print(f"Found {len(links)} hymn links on first page")

    print("\n=== HYMN PAGE ===")
    with open("test_hymn.html") as f:
        soup = BeautifulSoup(f, "html.parser")

    # Title
    # Looking for something like "1. Father, we praise thee"
    for h2 in soup.find_all("h2"):
        text = h2.text.strip()
        if "1." in text or "Father" in text:
            print(f"Potential Title in H2: {text}")

    title_elem = soup.select_one(".page-title, h1, #page-title")
    print("H1 Title:", title_elem.text.strip() if title_elem else "None")

    # Tables for text and tune info
    for tbl in soup.select("table"):
        if "text" in tbl.get("class", []) or "tune" in tbl.get("class", []):
            print(f"Table with class {tbl.get('class')}")
        else:
            print(
                "Table found. First row:",
                tbl.select_one("tr").text.strip() if tbl.select_one("tr") else "",
            )

    # Lyrics
    authority = soup.select_one("#authority_text")
    if authority:
        print("Found #authority_text")
        print(authority.text[:100])
    else:
        print("No #authority_text. Checking texts...")
        texts = soup.select(".text")
        for t in texts:
            print("Class .text snippet:", t.text[:100])


if __name__ == "__main__":
    evaluate()
