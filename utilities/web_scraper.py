import html
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.read().decode("utf-8", errors="ignore")


def scrape_bbc(limit=10):
    content = fetch("https://feeds.bbci.co.uk/news/rss.xml")
    root = ET.fromstring(content)
    channel = root.find("channel")

    results = []
    for item in channel.findall("item")[:limit]:
        title = item.findtext("title", "").strip()
        link = item.findtext("link", "").strip()
        if title and link:
            results.append((title, link))

    return results


def fetch_story(sid):
    try:
        item = json.loads(
            fetch(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json")
        )
    except Exception as e:
        print(f"Skipped story {sid}: {e}", file=sys.stderr)
        return None

    if not item:
        return None

    title = html.unescape(item.get("title", "")).strip()
    if not title:
        return None

    link = item.get("url") or f"https://news.ycombinator.com/item?id={sid}"
    return title, link


def scrape_hackernews(limit=10):
    raw = fetch("https://hacker-news.firebaseio.com/v0/topstories.json")
    story_ids = json.loads(raw)[:limit]

    with ThreadPoolExecutor(max_workers=8) as pool:
        stories = list(pool.map(fetch_story, story_ids))

    results = [s for s in stories if s]
    skipped = len(story_ids) - len(results)
    if skipped:
        print(f"{skipped} stories could not be loaded", file=sys.stderr)

    return results


def display(source, headlines):
    print(f"\n{source}")
    print("  " + "=" * 50)
    if not headlines:
        print("Nothing came back, please check your connection")
        return
    for i, (title, link) in enumerate(headlines, 1):
        print(f"\n  {i}. {title}")
        print(f"  {link}")


def main():
    print("\nWEB SCRAPER")
    print("=" * 40)
    print("Pulls headlines from BBC and Hacker News.\n")

    while True:
        print("1. BBC News")
        print("2. Hacker News")
        print("3. Both")
        print("4. Exit")

        choice = input("\nPick: ").strip()

        if choice == "4":
            print("\nStay informed!")
            break

        if choice not in ("1", "2", "3"):
            print("1-4 only!")
            continue

        print("\nPlease wait while fetching takes place...")
        for source, scraper, wanted in (
            ("BBC News", scrape_bbc, ("1", "3")),
            ("Hacker News", scrape_hackernews, ("2", "3")),
        ):
            if choice not in wanted:
                continue
            try:
                display(source, scraper())
            except Exception as e:
                print(f"Failed to fetch {source}: {e}")

        print()


if __name__ == "__main__":
    main()
