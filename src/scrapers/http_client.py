"""HTTP client with retry logic and rate limiting."""
import asyncio
import time
from typing import Optional

import httpx

from src.app.config import get_settings
from src.utils.logger import logger

settings = get_settings()


class HTTPClient:
    """HTTP client with retry logic, backoff, and rate limiting."""

    def __init__(
        self,
        timeout: int = settings.request_timeout,
        max_retries: int = settings.max_retries,
        backoff_factor: float = 2.0,
    ):
        """Initialize HTTP client.

        Args:
            timeout: Request timeout in seconds
            max_retries: Maximum number of retries
            backoff_factor: Exponential backoff multiplier
        """
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.last_request_time = 0
        self.min_request_interval = 1.0  # Minimum 1 second between requests

    async def get(self, url: str, **kwargs) -> Optional[str]:
        """Fetch URL with retry logic.

        Args:
            url: URL to fetch
            **kwargs: Additional arguments for httpx.AsyncClient.get

        Returns:
            Response text or None if failed
        """
        headers = kwargs.pop("headers", {})
        headers.setdefault("User-Agent", settings.user_agent)

        retry_count = 0
        while retry_count <= self.max_retries:
            try:
                # Rate limiting
                elapsed = time.time() - self.last_request_time
                if elapsed < self.min_request_interval:
                    await asyncio.sleep(self.min_request_interval - elapsed)

                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        url,
                        headers=headers,
                        timeout=self.timeout,
                        **kwargs,
                    )
                    self.last_request_time = time.time()

                    if response.status_code == 200:
                        logger.info(f"✅ Fetched {url}")
                        return response.text

                    if response.status_code == 429:  # Too many requests
                        wait_time = self.backoff_factor ** retry_count
                        logger.warning(f"⏱️ Rate limited, waiting {wait_time}s")
                        await asyncio.sleep(wait_time)
                        retry_count += 1
                        continue

                    if response.status_code >= 500:  # Server error
                        logger.warning(
                            f"⚠️ Server error {response.status_code} for {url}"
                        )
                        wait_time = self.backoff_factor ** retry_count
                        await asyncio.sleep(wait_time)
                        retry_count += 1
                        continue

                    # Other error
                    logger.error(
                        f"❌ HTTP {response.status_code} for {url}: "
                        f"{response.text[:100]}"
                    )
                    return None

            except httpx.TimeoutException:
                logger.warning(f"⏱️ Timeout fetching {url}")
                wait_time = self.backoff_factor ** retry_count
                await asyncio.sleep(wait_time)
                retry_count += 1

            except httpx.RequestError as e:
                logger.error(f"❌ Request error for {url}: {str(e)}")
                wait_time = self.backoff_factor ** retry_count
                await asyncio.sleep(wait_time)
                retry_count += 1

            except Exception as e:
                logger.error(f"❌ Unexpected error fetching {url}: {str(e)}")
                return None

        logger.error(f"❌ Failed to fetch {url} after {self.max_retries} retries")
        return None

    def get_sync(self, url: str, **kwargs) -> Optional[str]:
        """Synchronous version of get method.

        Args:
            url: URL to fetch
            **kwargs: Additional arguments for httpx.Client.get

        Returns:
            Response text or None if failed
        """
        headers = kwargs.pop("headers", {})
        headers.setdefault("User-Agent", settings.user_agent)

        retry_count = 0
        while retry_count <= self.max_retries:
            try:
                # Rate limiting
                elapsed = time.time() - self.last_request_time
                if elapsed < self.min_request_interval:
                    time.sleep(self.min_request_interval - elapsed)

                with httpx.Client() as client:
                    response = client.get(
                        url,
                        headers=headers,
                        timeout=self.timeout,
                        **kwargs,
                    )
                    self.last_request_time = time.time()

                    if response.status_code == 200:
                        logger.info(f"✅ Fetched {url}")
                        return response.text

                    if response.status_code >= 500:
                        logger.warning(f"⚠️ Server error {response.status_code}")
                        wait_time = self.backoff_factor ** retry_count
                        time.sleep(wait_time)
                        retry_count += 1
                        continue

                    logger.error(f"❌ HTTP {response.status_code} for {url}")
                    return None

            except httpx.TimeoutException:
                logger.warning(f"⏱️ Timeout fetching {url}")
                wait_time = self.backoff_factor ** retry_count
                time.sleep(wait_time)
                retry_count += 1

            except Exception as e:
                logger.error(f"❌ Error fetching {url}: {str(e)}")
                return None

        return None
