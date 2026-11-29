# Design

## Context

`run_speedtest()` is a generator that yields one `DownloadResult` per download. On a failure
`download()` raises `SpeedTestError`, which ends the generator, so the series cannot go on. `run_pong()`
in `cli.py` catches the error, prints it and sets exit code 1. `print_statistics()` only knows the
completed results, so it cannot show how many downloads failed.

## Goals / Non-Goals

**Goals:**
- Keep one HTTP session for the whole series, including after a failure.
- Keep `calculate_statistics()` working on completed downloads only.

**Non-Goals:**
- Changing how a single download is measured.

## Decisions

### The series yields the error instead of raising it

`run_speedtest()` catches `SpeedTestError` for each download and yields it in place of the result,
so it yields `DownloadResult | SpeedTestError`. The caller tells them apart with `isinstance`.

Alternatives:
- Loop in `cli.py` and call `download()` directly: moves the `requests.Session` into the CLI.
- Add an `error` field to `DownloadResult`: every user of the result then has to check for a missing
  size and time.

### A failed download is a result line, not a log record

`run_pong()` prints `Download failed for seq=N: <reason>` to stdout with `print(..., flush=True)`,
like `ping` prints `Request timeout for icmp_seq N`. A lost download is a measurement result, and one
stream keeps the lines in order when the output is piped or saved. Logging stays for program errors.
`SpeedTestError` messages drop their `Download failed: ` prefix and carry only the reason, so the
line does not repeat it.

Alternative: `logger.error` to stderr. Lets `2>/dev/null` hide failures, but the lines lose their
place among the results and drop out of `pong | tee log`.

### The CLI counts the downloads made

`run_pong()` counts every yielded item as a download made and keeps only the `DownloadResult` items
for `calculate_statistics()`. `print_statistics()` gets the number made along with the results and
prints `N downloads, M completed, P% failed`. The failed share is `(made - completed) / made`,
with one decimal, like `ping`. A download stopped by Ctrl+C was never yielded, so it is not counted.

### Exit code from the completed count

`run_pong()` returns 0 if at least one download completed and 1 otherwise. This replaces the current
"any failure gives 1" rule and matches the existing Ctrl+C rule.

## Risks / Trade-offs

- [A bad URL prints the same error for every download] → Accepted for now; fatal errors are out of
  scope (see proposal).
- [Failure lines can no longer be split off with `2>`] → Same as `ping`; the statistics still give the
  failed share.
- [Scripts that relied on exit code 1 for any failure] → Called out as **BREAKING** in the proposal
  and README.
