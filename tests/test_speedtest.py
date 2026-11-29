import pytest

from pong.speedtest import SpeedTestError, run_speedtest

URL = "https://example.com/file"


def test_run_speedtest_downloads_url_count_times(mocked_responses):
    mocked_responses.get(URL, body=b"x" * 1000)

    results = list(run_speedtest(URL, count=3))

    assert [result.size_bytes for result in results] == [1000, 1000, 1000]
    assert len(mocked_responses.calls) == 3


def test_run_speedtest_fails_on_http_error(mocked_responses):
    mocked_responses.get(URL, status=404)

    with pytest.raises(SpeedTestError, match="404 Client Error"):
        list(run_speedtest(URL))
