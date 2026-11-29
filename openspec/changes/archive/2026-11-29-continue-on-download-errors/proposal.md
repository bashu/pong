# Proposal

## Why

Today one failed download stops the whole series. `ping` does not stop on a lost packet: it reports
it, keeps going and shows the loss in the statistics. On an unstable connection one timeout should
not throw away the rest of the measurement.

## What Changes

- A failed download no longer stops the series. Like `ping` with a lost packet, the tool prints a
  result line with the sequence number and the reason to stdout and goes on to the next download.
- The statistics show how many downloads were made, how many completed and the failed share in
  percent, like `ping` packet loss.
- Exit code: 0 if at least one download completed, 1 if none did (like Linux `ping`). Before, any
  failure gave 1. **BREAKING** for scripts that treat exit code 1 as "something failed".
- README.md describes the new failure behavior.

## Out of Scope

- Retrying a failed download. Each sequence number is one attempt.
- Treating some errors as fatal (for example, a malformed URL or an unknown host). Every failure is
  handled the same way, so a bad URL prints one error per download.
- New flags, such as a limit on failures or a deadline.
- Counting a download stopped by Ctrl+C as failed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `pong`: "Failure handling" changes from stopping the series to continuing it; "Series statistics"
  adds made/completed counts and the failed share.

## Impact

- `src/pong/speedtest.py`: the series reports a failure for one download instead of ending.
- `src/pong/cli.py`: per-download error line, new statistics line, new exit code rule.
- `tests/test_speedtest.py`, `README.md`.
- No new dependencies.
