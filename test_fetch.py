from pathlib import Path

import requests
from bs4 import BeautifulSoup


URL = "https://www.derekprincearmenia.com/onlinebible/43/3/"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
    )
}


def main():
    try:
        response = requests.get(
            URL,
            headers=HEADERS,
            timeout=20,
        )

        print("Status code:", response.status_code)
        print("Final URL:", response.url)
        print("HTML length:", len(response.text))

        response.raise_for_status()

        html_file = Path("chapter.html")
        html_file.write_text(
            response.text,
            encoding="utf-8",
        )

        soup = BeautifulSoup(response.text, "html.parser")

        if soup.title:
            print("Page title:", soup.title.get_text(strip=True))
        else:
            print("Page title չի գտնվել")

        print("\nHTML-ը պահպանվեց chapter.html ֆայլում։")

    except requests.Timeout:
        print("Սխալ․ կայքը 20 վայրկյանի ընթացքում չպատասխանեց։")

    except requests.RequestException as error:
        print("Կայքին միանալու սխալ․")
        print(error)

    except OSError as error:
        print("Ֆայլը պահպանելու սխալ․")
        print(error)


if __name__ == "__main__":
    main()