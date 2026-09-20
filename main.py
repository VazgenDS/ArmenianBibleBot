"""Compatibility entry point.

The application lives in app.py. Running `python main.py` is supported
for convenience, but `python app.py` is the preferred command.
"""

import asyncio

from app import main


if __name__ == "__main__":
    asyncio.run(main())
