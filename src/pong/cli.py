import argparse
import logging
import os
import sys
from urllib.parse import urlsplit

from .speedtest import (
    DEFAULT_URL,
    REQUEST_COUNT,
    DownloadResult,
    SpeedTestError,
    calculate_statistics,
    run_speedtest,
)

# Shells report a process killed by a signal as 128 + its number, and command line tools follow this.
EXIT_INTERRUPTED = 130  # SIGINT (2), Ctrl+C
EXIT_BROKEN_PIPE = 141  # SIGPIPE (13), like ping


def parse_positive_int(value: str) -> int:
    """Convert a command line value to a positive integer."""
    try:
        number = int(value)

    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid integer: {value!r}") from None

    if number < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1, got {number}")

    return number


def get_host(url: str) -> str:
    """Return the host part of the URL, or the URL itself when it has none."""
    try:
        return urlsplit(url).hostname or url

    except ValueError:
        return url


def print_statistics(host: str, made: int, results: list[DownloadResult]) -> None:
    """Print a ping-style summary of the downloads made and the completed ones among them."""
    print(f"\n--- {host} pong statistics ---")
    failed_percent = (made - len(results)) / made * 100 if made else 0
    downloads = (
        f"{made} downloads, {len(results)} completed, {failed_percent:.1f}% failed"
    )

    if not results:
        print(downloads)
        return

    summary = calculate_statistics(results)
    times = (
        summary.min_seconds,
        summary.avg_seconds,
        summary.max_seconds,
        summary.stddev_seconds,
    )
    print(
        f"{downloads}, {summary.total_bytes} bytes received in {summary.total_seconds:.3f} s"
    )
    print(
        f"time min/avg/max/stddev = {'/'.join(f'{seconds * 1000:.1f}' for seconds in times)} ms"
    )
    print(f"average speed = {summary.speed / 1e6:.1f} Mbit/s")


def main() -> int:
    """Download the URL several times, print ping-style results and return the exit code."""
    parser = argparse.ArgumentParser(prog="pong", description="Measure download speed.")
    parser.add_argument(
        "url",
        nargs="?",  # means optional
        default=DEFAULT_URL,
        help="address of a large file to download (default: 50 MB Cloudflare test file)",
    )
    parser.add_argument(
        "-c",
        "--count",
        type=parse_positive_int,  # parse / convert
        default=REQUEST_COUNT,
        help=f"number of downloads to make (default: {REQUEST_COUNT})",
    )
    args = parser.parse_args()

    logging.basicConfig(format="%(levelname)s: %(message)s", level=logging.WARNING)

    try:
        exit_code = run_pong(args.url, count=args.count)
        # Flush here so that a closed pipe is reported now, not later while Python shuts down.
        sys.stdout.flush()
        return exit_code

    except BrokenPipeError:
        # The reader of the output has gone away (for example, `pong | head -3`). Point stdout at devnull
        # so that Python does not fail again while flushing it at exit, as the Python documentation advises.
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        return EXIT_BROKEN_PIPE

    except KeyboardInterrupt:
        # Ctrl+C during the downloads is handled in run_pong; this catches the rare press outside them,
        # for example while the statistics are being printed.
        return EXIT_INTERRUPTED


def run_pong(url: str, *, count: int) -> int:
    """Download the URL the given number of times, print ping-style results and return the exit code."""
    host = get_host(url)
    made = 0
    results = []
    print(f"PONG {url}: {count} downloads", flush=True)

    try:
        for seq, result in enumerate(run_speedtest(url, count=count), start=1):
            made = seq

            # Like ping with a lost packet, a failed download is a result line and the series goes on.
            if isinstance(result, SpeedTestError):
                print(f"Download failed for seq={seq}: {result}", flush=True)
                continue

            results.append(result)
            print(
                f"{result.size_bytes} bytes from {host}: seq={seq} "
                f"time={result.elapsed_seconds * 1000:.1f} ms speed={result.speed / 1e6:.1f} Mbit/s",
                flush=True,
            )

    except KeyboardInterrupt:
        # Like ping, Ctrl+C stops the series and still shows what was measured.
        pass

    print_statistics(host, made, results)
    return 0 if results else 1
