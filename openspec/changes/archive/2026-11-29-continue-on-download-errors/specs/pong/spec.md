# Spec Delta

## MODIFIED Requirements

### Requirement: Series statistics

After the series, the tool SHALL print a summary with the number of downloads made, the number
completed, the failed share in percent, the total amount of downloaded data, the total time, the
minimum, average, maximum and standard deviation of the download time, and the average speed over
the completed downloads.

#### Scenario: Series completes

- **WHEN** all downloads complete
- **THEN** the summary shows the total bytes received, `time min/avg/max/stddev` in milliseconds
  and `average speed`, calculated as total bytes divided by total download time

#### Scenario: Some downloads failed

- **WHEN** the user runs `pong -c 10` and 2 of the downloads fail
- **THEN** the summary starts with `10 downloads, 8 completed, 20.0% failed`, and the time and
  speed figures cover only the 8 completed downloads

#### Scenario: No download completed

- **WHEN** every download in the series fails
- **THEN** the summary shows `100.0% failed` and no time or speed figures

### Requirement: Failure handling

If a download fails, the tool SHALL print a result line with the sequence number of that download
and the reason to stdout, in order with the other result lines, and SHALL go on with the next
download, like `ping` does with a lost packet. After the series,
the tool SHALL exit with code 0 if at least one download completed, or 1 if none did. Failures
include network errors, timeouts, HTTP error responses and empty responses.

#### Scenario: HTTP error

- **WHEN** the server answers download 3 with an HTTP error such as 404
- **THEN** the tool prints `Download failed for seq=3: 404 Client Error: ...` to stdout, right after
  the line for download 2, and starts download 4

#### Scenario: Some downloads failed

- **WHEN** at least one download completed and others failed
- **THEN** the tool prints the statistics and exits with code 0

#### Scenario: All downloads failed

- **WHEN** every download in the series fails, for example because the host is unreachable
- **THEN** the tool prints one error line per download, prints the statistics and exits with code 1
