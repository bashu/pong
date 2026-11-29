# Tasks

## 1. Series continues after a failure

- [x] 1.1 In `run_speedtest()`, yield `SpeedTestError` for a failed download instead of raising it,
  drop the `Download failed: ` prefix from `SpeedTestError` messages and update the docstring; verify with a test where the second of three downloads returns 404 and
  the series yields result, error, result
- [x] 1.2 Update `test_run_speedtest_fails_on_http_error` to expect a yielded error instead of a raised
  one and verify `uv run pytest` passes

## 2. CLI output and exit code

- [x] 2.1 In `run_pong()`, print `Download failed for seq=N: <reason>` to stdout with flush for a yielded
  error, keep going and return 0 if at least one download completed, else 1; verify with a test that
  checks the line order in stdout and a test for each exit code
- [x] 2.2 In `print_statistics()`, print `N downloads, M completed, P% failed, X bytes received in Y s`,
  or `N downloads, 0 completed, 100.0% failed` with no time or speed lines; verify with a test that
  checks the summary for 2 of 10 failed downloads and for all failed
- [x] 2.3 Update README.md: the usage example's statistics line and the failure paragraph (series goes on,
  exit codes 0 and 1); verify the example matches real output of `uv run pong -c 3`

## 3. Check

- [x] 3.1 Run `uv run pong -c 3 https://example.invalid/` and verify three error lines, `100.0% failed`
  and exit code 1
- [x] 3.2 Run `openspec validate continue-on-download-errors --strict` and verify it passes

## Workflow follow-up

- Archive the change with `/openspec-archive-change` after review.
