import statistics
import time
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

import requests
import urllib3

DEFAULT_URL = "https://speed.cloudflare.com/__down?bytes=50000000"
CHUNK_SIZE = 64 * 1024
DEFAULT_TIMEOUT = 30
REQUEST_COUNT = 10
USER_AGENT = "pong/0.1.0"


class SpeedTestError(Exception):
    """Download speed could not be measured."""


@dataclass(frozen=True, slots=True)
class DownloadResult:
    """Amount of downloaded data and the time it took."""

    size_bytes: int
    elapsed_seconds: float

    @property
    def speed(self) -> float:
        """Average download speed in bits per second."""
        return self.size_bytes * 8 / self.elapsed_seconds


def run_speedtest(
    url: str = DEFAULT_URL,
    *,
    count: int = REQUEST_COUNT,
    timeout: float = DEFAULT_TIMEOUT,
) -> Iterator[DownloadResult | SpeedTestError]:
    """Download the URL several times in a row, waiting for each response to finish.

    Each download yields its result as soon as it completes, or the SpeedTestError it failed with,
    and the series goes on, like ping after a lost packet.
    """

    if count < 1:
        raise ValueError(f"count must be at least 1, got {count}")

    return _run_speedtest(url, count=count, timeout=timeout)


def _run_speedtest(
    url: str, *, count: int, timeout: float
) -> Iterator[DownloadResult | SpeedTestError]:

    with requests.Session() as session:
        session.headers["User-Agent"] = USER_AGENT

        for _ in range(count):
            try:
                yield download(session, url, timeout=timeout)

            except SpeedTestError as error:
                yield error


def download(session: requests.Session, url: str, *, timeout: float) -> DownloadResult:
    """Download the URL completely and return how much data was received and how long it took."""
    start = time.perf_counter()
    size_bytes = 0

    try:
        with session.get(url, stream=True, timeout=timeout) as response:
            response.raise_for_status()

            # Count the bytes as they came over the network: iter_content() would unpack a compressed
            # response (Content-Encoding: gzip and the like) and overstate the speed.
            for chunk in response.raw.stream(CHUNK_SIZE, decode_content=False):
                size_bytes += len(chunk)

    # Reading the raw stream bypasses requests, so network errors come straight from urllib3.
    except (requests.RequestException, urllib3.exceptions.HTTPError) as error:
        raise SpeedTestError(str(error)) from error

    elapsed = time.perf_counter() - start

    if not size_bytes:
        raise SpeedTestError("no data received")

    return DownloadResult(size_bytes, elapsed)


@dataclass(frozen=True, slots=True)
class SeriesStatistics:
    """Summary of several downloads: totals, download time spread and overall speed."""

    count: int
    total_bytes: int
    total_seconds: float
    min_seconds: float
    avg_seconds: float
    max_seconds: float
    stddev_seconds: float

    @property
    def speed(self) -> float:
        """Average download speed over the whole series in bits per second."""
        return self.total_bytes * 8 / self.total_seconds


def calculate_statistics(results: Iterable[DownloadResult]) -> SeriesStatistics:
    """Summarize at least one download into series statistics."""
    results = list(results)

    if not results:
        raise ValueError("at least one download result is required")

    durations = [result.elapsed_seconds for result in results]
    return SeriesStatistics(
        count=len(results),
        total_bytes=sum(result.size_bytes for result in results),
        total_seconds=sum(durations),
        min_seconds=min(durations),
        avg_seconds=statistics.fmean(durations),
        max_seconds=max(durations),
        stddev_seconds=statistics.pstdev(durations),
    )
