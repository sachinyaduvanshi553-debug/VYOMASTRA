"""Abstract atmospheric data provider with HTTP timeout and retry support."""
from abc import ABC, abstractmethod
import logging
import time
import httpx
from ..schemas.atmospheric_metadata import AtmosphericProviderInfo
from ..schemas.atmospheric_profile import AtmosphericProfile

logger = logging.getLogger(__name__)


class ProviderConfigurationError(RuntimeError):
    """Raised when required provider credentials are missing."""


class ProviderFetchError(RuntimeError):
    """Raised when an external provider HTTP request or payload decoding fails."""


class BaseAtmosphericProvider(ABC):
    """Interface for atmospheric profile providers."""

    provider_id: str

    def __init__(self, timeout_s: float = 15.0, max_retries: int = 2) -> None:
        self.timeout_s = timeout_s
        self.max_retries = max_retries

    @abstractmethod
    def get_status(self) -> AtmosphericProviderInfo:
        ...

    @abstractmethod
    def retrieve_profile(
        self,
        latitude_deg: float,
        longitude_deg: float,
        timestamp_utc: str,
        **kwargs,
    ) -> AtmosphericProfile:
        ...

    def _http_get_with_retry(self, url: str, params: dict | None = None, headers: dict | None = None) -> httpx.Response:
        last_exc: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout_s, follow_redirects=True) as client:
                    resp = client.get(url, params=params, headers=headers)
                    resp.raise_for_status()
                    return resp
            except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.RequestError) as exc:
                last_exc = exc
                logger.warning(
                    "Provider %s HTTP attempt %d/%d failed: %s",
                    self.provider_id,
                    attempt + 1,
                    self.max_retries + 1,
                    exc,
                )
                if attempt < self.max_retries:
                    time.sleep(0.25 * (attempt + 1))
        raise ProviderFetchError(f"Failed fetching from {self.provider_id}: {last_exc}")
