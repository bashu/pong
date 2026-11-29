import pytest

from pong.speedtest import (
    DownloadResult,
    SpeedTestError,
    calculate_statistics,
    run_speedtest,
)

URL = "https://example.com/file"


def test_run_speedtest_downloads_url_count_times(mocked_responses):
    mocked_responses.get(URL, body=b"x" * 1000)

    results = list(run_speedtest(URL, count=3))

    assert [result.size_bytes for result in results] == [1000, 1000, 1000]
    assert len(mocked_responses.calls) == 3


def test_run_speedtest_yields_error_on_http_error(mocked_responses):
    mocked_responses.get(URL, status=404)

    [error] = run_speedtest(URL, count=1)

    assert isinstance(error, SpeedTestError)
    assert str(error).startswith("404 Client Error")


def test_run_speedtest_continues_after_failed_download(mocked_responses):
    mocked_responses.get(URL, body=b"x" * 1000)
    mocked_responses.get(URL, status=404)
    mocked_responses.get(URL, body=b"x" * 1000)

    results = list(run_speedtest(URL, count=3))

    assert [type(result) for result in results] == [
        DownloadResult,
        SpeedTestError,
        DownloadResult,
    ]


def test_calculate_statistics_summarizes_downloads():
    results = [
        DownloadResult(1000, 0.1),
        DownloadResult(2000, 0.2),
        DownloadResult(3000, 0.3),
    ]

    summary = calculate_statistics(results)

    assert summary.count == 3
    assert summary.total_bytes == 6000
    assert summary.total_seconds == pytest.approx(0.6)
    assert summary.min_seconds == pytest.approx(0.1)
    assert summary.avg_seconds == pytest.approx(0.2)
    assert summary.max_seconds == pytest.approx(0.3)
    assert summary.stddev_seconds == pytest.approx(0.0816497)
    assert summary.speed == pytest.approx(80000)


def test_calculate_statistics_requires_results():
    with pytest.raises(ValueError, match="at least one download result is required"):
        calculate_statistics([])
