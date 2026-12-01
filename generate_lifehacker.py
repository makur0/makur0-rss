import requests
from bs4 import BeautifulSoup
from feedgen.feed import FeedGenerator
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def generate_lifehacker_rss(output_filename="lifehacker_feed.xml"):
    # Target Lifehacker Entertainment page and RSS feeds
    urls = [
        "https://lifehacker.com/entertainment",
        "https://lifehacker.com/rss/regular/entertainment",
        "https://lifehacker.com/rss"
    ]
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }

    print("Fetching Lifehacker Entertainment articles...")
    fg = FeedGenerator()
    fg.title("Lifehacker - Out-of-Touch Guide")
    fg.link(href="https://lifehacker.com/entertainment", rel="alternate")
    fg.description("Lifehacker Entertainment articles matching 'Out-of-Touch'")
    fg.language("en")

    seen_links = set()
    articles_found = 0

    for url in urls:
        try:
            response = requests.get(url, headers=headers, timeout=20, verify=False)
            if response.status_code != 200:
                continue

            soup = BeautifulSoup(
                response.text, 
                "xml" if "rss" in url or "xml" in response.headers.get("Content-Type", "") else "html.parser"
            )

            # 1. Handle RSS XML items
            if soup.find("item"):
                for item in soup.find_all("item"):
                    title_elem = item.find("title")
                    link_elem = item.find("link")
                    desc_elem = item.find("description")

                    title = title_elem.get_text(strip=True) if title_elem else ""
                    href = link_elem.get_text(strip=True) if link_elem else ""
                    desc = desc_elem.get_text(strip=True) if desc_elem else title

                    text_to_check = (title + " " + desc).lower()

                    # Filter for "out-of-touch" or "out of touch"
                    if ("out-of-touch" in text_to_check or "out of touch" in text_to_check) and href not in seen_links:
                        seen_links.add(href)
                        articles_found += 1

                        fe = fg.add_entry()
                        fe.id(href)
                        fe.title(title)
                        fe.link(href=href)
                        fe.description(desc)

            # 2. Handle HTML links
            else:
                for a_tag in soup.find_all("a", href=True):
                    href = a_tag["href"]

                    if href.startswith("/"):
                        href = "https://lifehacker.com" + href

                    title = a_tag.get_text(strip=True)
                    text_to_check = title.lower()

                    if (
                        "lifehacker.com" in href 
                        and ("out-of-touch" in text_to_check or "out of touch" in text_to_check)
                        and href not in seen_links 
                        and len(title) > 10
                    ):
                        seen_links.add(href)
                        articles_found += 1

                        fe = fg.add_entry()
                        fe.id(href)
                        fe.title(title)
                        fe.link(href=href)
                        fe.description(title)

        except Exception as e:
            print(f"Warning: Failed to parse {url}: {e}")

    # Fallback entry to avoid empty feed errors
    if articles_found == 0:
        fe = fg.add_entry()
        fe.id("https://lifehacker.com/entertainment")
        fe.title("Lifehacker - Out-of-Touch Guide")
        fe.link(href="https://lifehacker.com/entertainment")
        fe.description("No new 'Out-of-Touch' articles found yet.")

    fg.rss_file(output_filename)
    print(f"Done! Generated '{output_filename}' with {articles_found} articles.")

if __name__ == "__main__":
    generate_lifehacker_rss()
