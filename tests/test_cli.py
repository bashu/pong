from pong.cli import print_statistics, run_pong
from pong.speedtest import DownloadResult

URL = "https://example.com/file"


def test_run_pong_reports_failed_download_in_order(mocked_responses, capsys):
    mocked_responses.get(URL, body=b"x" * 1000)
    mocked_responses.get(URL, status=404)
    mocked_responses.get(URL, body=b"x" * 1000)

    exit_code = run_pong(URL, count=3)

    lines = capsys.readouterr().out.splitlines()
    assert lines[1].startswith("1000 bytes from example.com: seq=1 ")
    assert lines[2].startswith("Download failed for seq=2: 404 Client Error")
    assert lines[3].startswith("1000 bytes from example.com: seq=3 ")
    assert exit_code == 0


def test_run_pong_fails_when_no_download_completes(mocked_responses, capsys):
    mocked_responses.get(URL, status=404)

    exit_code = run_pong(URL, count=3)

    out = capsys.readouterr().out
    assert out.count("Download failed for seq=") == 3
    assert "3 downloads, 0 completed, 100.0% failed" in out
    assert exit_code == 1


def test_print_statistics_shows_failed_share(capsys):
    print_statistics("example.com", 10, [DownloadResult(1000, 0.1)] * 8)

    lines = capsys.readouterr().out.splitlines()
    assert (
        lines[2]
        == "10 downloads, 8 completed, 20.0% failed, 8000 bytes received in 0.800 s"
    )
    assert lines[3].startswith("time min/avg/max/stddev = ")
    assert lines[4].startswith("average speed = ")


def test_print_statistics_without_completed_downloads(capsys):
    print_statistics("example.com", 10, [])

    lines = capsys.readouterr().out.splitlines()
    assert lines[2:] == ["10 downloads, 0 completed, 100.0% failed"]
