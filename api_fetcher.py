   """
api_fetcher.py
--------------
Fetch, parse, search, and filter data from public REST APIs.
Author : Pranaya Jinka
APIs   : JSONPlaceholder (users, posts), Open Library (books), REST Countries

HOW TO USE IN COLAB:
  - Just run the cell — menus will guide you
  - Or call functions directly:
      search_posts("love")
      search_users("Bret")
      search_books("machine learning")
      search_countries("india")
"""

import requests
import json
import sys
from datetime import datetime

# ─────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────
BASE_URLS = {
    "posts":     "https://jsonplaceholder.typicode.com/posts",
    "users":     "https://jsonplaceholder.typicode.com/users",
    "comments":  "https://jsonplaceholder.typicode.com/comments",
    "books":     "https://openlibrary.org/search.json",
    "countries": "https://restcountries.com/v3.1/all",
}

TIMEOUT = 10   # seconds


# ─────────────────────────────────────────
#  DISPLAY HELPERS
# ─────────────────────────────────────────
def separator(char="=", n=60):
    print(char * n)

def header(title):
    separator()
    print(f"  {title}")
    separator()

def section(title):
    print(f"\n--- {title} ---")


# ─────────────────────────────────────────
#  CORE: FETCH WITH ERROR HANDLING
# ─────────────────────────────────────────
def fetch(url: str, params: dict = None) -> list | dict | None:
    """
    Fetch JSON from a URL with full error handling.
    Returns parsed JSON or None on failure.
    """
    try:
        print(f"Fetching: {url}")
        if params:
            print(f"Params  : {params}")

        response = requests.get(url, params=params, timeout=TIMEOUT)
        response.raise_for_status()   # raises for 4xx / 5xx

        data = response.json()
        print(f"Status  : {response.status_code} OK  |  Size: {len(response.content)} bytes")
        return data

    except requests.exceptions.ConnectionError:
        print("ERROR: No internet connection.")
    except requests.exceptions.Timeout:
        print(f"ERROR: Request timed out after {TIMEOUT}s.")
    except requests.exceptions.HTTPError as e:
        print(f"ERROR: HTTP {e.response.status_code} - {e}")
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Request failed - {e}")
    except json.JSONDecodeError:
        print("ERROR: Response is not valid JSON.")
    return None


# ─────────────────────────────────────────
#  FEATURE 1 — POSTS  (with search + filter)
# ─────────────────────────────────────────
def search_posts(keyword: str = "", user_id: int = None, limit: int = 5):
    """
    Fetch posts. Filter by keyword in title/body, and optionally by userId.
    """
    header("POSTS - JSONPlaceholder API")

    params = {}
    if user_id:
        params["userId"] = user_id

    data = fetch(BASE_URLS["posts"], params=params if params else None)
    if data is None:
        return

    # Filter by keyword
    if keyword:
        keyword_lower = keyword.lower()
        results = [
            p for p in data
            if keyword_lower in p["title"].lower()
            or keyword_lower in p["body"].lower()
        ]
        print(f"\nFilter  : keyword='{keyword}' | matched {len(results)} / {len(data)} posts")
    else:
        results = data

    results = results[:limit]

    if not results:
        print("No posts matched your search.")
        return

    print(f"Showing : {len(results)} post(s)\n")
    for post in results:
        print(f"  ID      : {post['id']}  |  User ID: {post['userId']}")
        print(f"  Title   : {post['title'].capitalize()}")
        print(f"  Body    : {post['body'][:80].replace(chr(10), ' ')}...")
        print()


# ─────────────────────────────────────────
#  FEATURE 2 — USERS  (search by name / city)
# ─────────────────────────────────────────
def search_users(keyword: str = ""):
    """
    Fetch all users. Search by name, username, email, or city.
    """
    header("USERS - JSONPlaceholder API")

    data = fetch(BASE_URLS["users"])
    if data is None:
        return

    if keyword:
        kw = keyword.lower()
        results = [
            u for u in data
            if kw in u["name"].lower()
            or kw in u["username"].lower()
            or kw in u["email"].lower()
            or kw in u["address"]["city"].lower()
        ]
        print(f"\nFilter  : '{keyword}' | matched {len(results)} / {len(data)} users")
    else:
        results = data

    if not results:
        print("No users matched your search.")
        return

    print(f"Showing : {len(results)} user(s)\n")
    for u in results:
        print(f"  Name     : {u['name']}  (@{u['username']})")
        print(f"  Email    : {u['email']}")
        print(f"  Phone    : {u['phone']}")
        print(f"  City     : {u['address']['city']}, {u['address']['zipcode']}")
        print(f"  Company  : {u['company']['name']}")
        print()


# ─────────────────────────────────────────
#  FEATURE 3 — BOOKS  (Open Library search)
# ─────────────────────────────────────────
def search_books(query: str = "python programming", limit: int = 5):
    """
    Search books from Open Library by title / author / subject.
    """
    header(f"BOOKS - Open Library API | Query: '{query}'")

    params = {"q": query, "limit": limit, "fields": "title,author_name,first_publish_year,subject,isbn"}
    data = fetch(BASE_URLS["books"], params=params)
    if data is None:
        return

    docs = data.get("docs", [])
    total = data.get("numFound", 0)

    print(f"\nTotal found : {total} books  |  Showing: {len(docs)}\n")

    if not docs:
        print("No books found for that query.")
        return

    for i, book in enumerate(docs, 1):
        title   = book.get("title", "N/A")
        authors = ", ".join(book.get("author_name", ["Unknown"]))
        year    = book.get("first_publish_year", "N/A")
        subjects = book.get("subject", [])
        subject_str = ", ".join(subjects[:3]) if subjects else "N/A"
        isbn    = book.get("isbn", ["N/A"])[0] if book.get("isbn") else "N/A"

        print(f"  [{i}] {title}")
        print(f"       Author  : {authors}")
        print(f"       Year    : {year}  |  ISBN: {isbn}")
        print(f"       Subject : {subject_str}")
        print()


# ─────────────────────────────────────────
#  FEATURE 4 — COUNTRIES  (search + filter)
# ─────────────────────────────────────────
def search_countries(keyword: str = "", region: str = "", limit: int = 5):
    """
    Fetch countries. Filter by name or region (Africa, Asia, Europe, etc.)
    """
    header("COUNTRIES - REST Countries API")

    data = fetch(BASE_URLS["countries"])
    if data is None:
        return

    results = data

    if keyword:
        kw = keyword.lower()
        results = [
            c for c in results
            if kw in c.get("name", {}).get("common", "").lower()
            or kw in c.get("name", {}).get("official", "").lower()
        ]
        print(f"\nFilter  : name='{keyword}' | matched {len(results)} countries")

    if region:
        results = [
            c for c in results
            if region.lower() in c.get("region", "").lower()
        ]
        print(f"Filter  : region='{region}' | matched {len(results)} countries")

    results = sorted(results, key=lambda c: c.get("name", {}).get("common", ""))[:limit]

    if not results:
        print("No countries matched your search.")
        return

    print(f"Showing : {len(results)} countr(y/ies)\n")

    for c in results:
        name       = c.get("name", {}).get("common", "N/A")
        official   = c.get("name", {}).get("official", "N/A")
        capital    = ", ".join(c.get("capital", ["N/A"]))
        population = f"{c.get('population', 0):,}"
        region_val = c.get("region", "N/A")
        subregion  = c.get("subregion", "N/A")
        currencies = c.get("currencies", {})
        curr_str   = ", ".join(
            f"{v.get('name','?')} ({k})" for k, v in currencies.items()
        ) if currencies else "N/A"
        languages  = ", ".join(c.get("languages", {}).values()) if c.get("languages") else "N/A"

        print(f"  Country    : {name} ({official})")
        print(f"  Capital    : {capital}")
        print(f"  Population : {population}")
        print(f"  Region     : {region_val} / {subregion}")
        print(f"  Currency   : {curr_str}")
        print(f"  Languages  : {languages}")
        print()


# ─────────────────────────────────────────
#  FEATURE 5 — COMMENTS  (filter by postId)
# ─────────────────────────────────────────
def search_comments(post_id: int = 1, keyword: str = ""):
    """
    Fetch comments for a specific post. Optionally filter by keyword.
    """
    header(f"COMMENTS - JSONPlaceholder API | Post ID: {post_id}")

    data = fetch(BASE_URLS["comments"], params={"postId": post_id})
    if data is None:
        return

    if keyword:
        kw = keyword.lower()
        results = [c for c in data if kw in c["body"].lower() or kw in c["name"].lower()]
        print(f"\nFilter  : keyword='{keyword}' | matched {len(results)} / {len(data)}")
    else:
        results = data

    print(f"Showing : {len(results)} comment(s)\n")

    for c in results:
        print(f"  From  : {c['name']}")
        print(f"  Email : {c['email']}")
        print(f"  Body  : {c['body'][:100]}...")
        print()


# ─────────────────────────────────────────
#  INTERACTIVE MENU
# ─────────────────────────────────────────
def menu():
    separator()
    print("  API DATA FETCHER - Pranaya Jinka")
    print(f"  {datetime.now().strftime('%d %b %Y  %H:%M:%S')}")
    separator()
    print("\n  Choose an option:")
    print("  [1] Search Posts")
    print("  [2] Search Users")
    print("  [3] Search Books (Open Library)")
    print("  [4] Search Countries")
    print("  [5] View Comments for a Post")
    print("  [6] Run All Demos")
    print("  [0] Exit")
    separator("-", 60)

    choice = input("Enter choice [1-6 or 0]: ").strip()

    if choice == "1":
        kw = input("Keyword to search in posts (or Enter to skip): ").strip()
        uid = input("Filter by User ID (or Enter to skip): ").strip()
        search_posts(keyword=kw, user_id=int(uid) if uid.isdigit() else None)

    elif choice == "2":
        kw = input("Search by name/username/city: ").strip()
        search_users(keyword=kw)

    elif choice == "3":
        q = input("Book search query [default: python programming]: ").strip()
        search_books(query=q if q else "python programming")

    elif choice == "4":
        kw  = input("Country name keyword (or Enter to skip): ").strip()
        reg = input("Region filter - Asia/Europe/Africa/Americas (or Enter to skip): ").strip()
        search_countries(keyword=kw, region=reg)

    elif choice == "5":
        pid = input("Post ID [default: 1]: ").strip()
        kw  = input("Keyword filter in comments (or Enter to skip): ").strip()
        search_comments(post_id=int(pid) if pid.isdigit() else 1, keyword=kw)

    elif choice == "6":
        run_all_demos()

    elif choice == "0":
        print("Goodbye!")
        sys.exit(0)

    else:
        print("Invalid choice. Please enter 1-6 or 0.")


def run_all_demos():
    """Run all features with preset demo inputs."""
    print("\n*** RUNNING ALL DEMOS ***\n")
    search_posts(keyword="qui", limit=3)
    search_users(keyword="")
    search_books(query="artificial intelligence", limit=3)
    search_countries(keyword="india")
    search_countries(region="Asia", limit=5)
    search_comments(post_id=1)


# ─────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────
if __name__ == "__main__":
    # In Colab: runs the interactive menu in a loop
    # To call directly: search_posts("love"), search_books("deep learning"), etc.
    while True:
        menu()
        print()
