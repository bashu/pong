# Pong Specification

## Purpose

Measure internet download speed from the command line by downloading a file from a given address
several times in a row and reporting per-download results and series statistics in a ping-like way.

## Requirements

### Requirement: Target address

The tool SHALL accept the address to download as an optional positional argument. When no address
is given, it SHALL use a 50 MB test file from Cloudflare.

#### Scenario: Address given

- **WHEN** the user runs `pong https://example.com/large-image.jpg`
- **THEN** every download in the series fetches `https://example.com/large-image.jpg`

#### Scenario: No address given

- **WHEN** the user runs `pong` without an address
- **THEN** the tool downloads the default 50 MB Cloudflare test file

### Requirement: Sequential complete downloads

The tool SHALL make 10 requests to the address by default, one after another, and SHALL wait until
each response is received in full before starting the next request. The number of requests SHALL
be configurable with `-c N` or `--count N`, where N is a positive integer.

#### Scenario: Default series

- **WHEN** the user runs `pong` without `-c`
- **THEN** the tool makes exactly 10 requests, never more than one at a time

#### Scenario: Custom count

- **WHEN** the user runs `pong -c 3`
- **THEN** the tool makes exactly 3 requests

#### Scenario: Invalid count

- **WHEN** the user passes a count that is not a positive integer, such as `-c 0` or `-c abc`
- **THEN** the tool prints a usage error, makes no requests and exits with code 2

### Requirement: Per-download report

The tool SHALL print one line for each completed download as soon as that download finishes,
showing the sequence number, received bytes, download time in milliseconds and download speed.

#### Scenario: Download completes

- **WHEN** a download in the series finishes
- **THEN** a line like `5000000 bytes from example.com: seq=1 time=498.0 ms speed=80.3 Mbit/s`
  appears immediately, even when the output is piped to another program

### Requirement: Series statistics

After the series, the tool SHALL print a summary with the number of completed downloads, the total
amount of downloaded data, the total time, the minimum, average, maximum and standard deviation of
the download time, and the average speed over the whole series.

#### Scenario: Series completes

- **WHEN** all downloads complete
- **THEN** the summary shows the total bytes received, `time min/avg/max/stddev` in milliseconds
  and `average speed`, calculated as total bytes divided by total download time

### Requirement: Speed units

Speed SHALL be reported in decimal megabits per second (1 Mbit = 1,000,000 bits), and the units
SHALL be documented in README.md. Downloaded data SHALL be counted as received over the network,
so that compressed responses do not inflate the speed.

#### Scenario: Compressed response

- **WHEN** the server sends the file compressed (for example, with `Content-Encoding: gzip`)
- **THEN** the reported bytes and speed are based on the compressed size actually received

### Requirement: Failure handling

If a download fails, the tool SHALL stop the series, print the reason to stderr, print the
statistics for the downloads completed so far and exit with code 1. Failures include network
errors, timeouts, HTTP error responses and empty responses.

#### Scenario: HTTP error

- **WHEN** the server answers with an HTTP error such as 404
- **THEN** the tool prints `ERROR: Download failed: ...` to stderr, prints the statistics
  and exits with code 1

### Requirement: Interruption

The tool SHALL handle being stopped early without printing a Python traceback.

#### Scenario: Ctrl+C during the series

- **WHEN** the user presses Ctrl+C while downloads are running
- **THEN** the tool stops, prints the statistics for the completed downloads and exits with code 0
  if at least one download completed, or 1 otherwise

#### Scenario: Output reader goes away

- **WHEN** the program reading the output exits early, for example `pong | head -2`
- **THEN** the tool exits quietly with code 141
