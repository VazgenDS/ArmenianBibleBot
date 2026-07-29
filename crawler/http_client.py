import time

import requests


class BibleHttpClient:
    def __init__(
        self,
        base_url: str,
        timeout: int = 30,
        max_retries: int = 3,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 "
                    "Chrome/120.0 Safari/537.36"
                )
            }
        )

    def get_chapter(
        self,
        book_id: int,
        chapter: int,
    ) -> str:
        url = (
            f"{self.base_url}/onlinebible/"
            f"{book_id}/{chapter}/"
        )

        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.session.get(
                    url,
                    timeout=self.timeout,
                )
                response.raise_for_status()
                return response.text

            except requests.RequestException as error:
                last_error = error

                print(
                    f"  Փորձ {attempt}/{self.max_retries} "
                    f"չհաջողվեց՝ {error}"
                )

                if attempt < self.max_retries:
                    time.sleep(attempt * 2)

        raise RuntimeError(
            f"Չհաջողվեց ներբեռնել էջը՝ {url}"
        ) from last_error

    def close(self) -> None:
        self.session.close()