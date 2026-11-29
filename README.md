# pong

Find out how fast your internet connection really is, right from the terminal.

Works like `ping`, but instead of tiny packets it downloads a whole file several times in a row
(10 by default) and shows how long each download took and how fast it was. By default it uses
a 50 MB test file from Cloudflare, but you can point it at any address, for example a large image.

## Getting started

You need [uv](https://docs.astral.sh/uv/). Get the code and run `pong` from the project folder:

```
$ git clone https://github.com/bashu/pong.git
$ cd pong
$ uv run pong
```

`uv run` installs everything `pong` needs on the first run. To have the `pong` command available
in any folder, install it as a tool:

```
$ uv tool install --editable .
$ pong
```

## Usage

```
$ pong -c 3 https://example.com/large-image.jpg
PONG https://example.com/large-image.jpg: 3 downloads
5000000 bytes from example.com: seq=1 time=498.0 ms speed=80.3 Mbit/s
5000000 bytes from example.com: seq=2 time=440.0 ms speed=90.9 Mbit/s
5000000 bytes from example.com: seq=3 time=452.0 ms speed=88.5 Mbit/s

--- example.com pong statistics ---
3 downloads, 3 completed, 0.0% failed, 15000000 bytes received in 1.390 s
time min/avg/max/stddev = 440.0/463.3/498.0/25.0 ms
average speed = 86.3 Mbit/s
```

Use `-c N` or `--count N` to set how many times to download the file (10 by default).

## Units

- **Speed** is shown in megabits per second (Mbit/s), where 1 Mbit = 1,000,000 bits.
  This is the unit internet providers use for their plans, so you can compare the result
  with what you pay for. To get megabytes per second (MB/s), divide by 8.
- **Data** is shown in bytes, counted as received over the network.
- **Time** is shown in milliseconds (ms) for each download and in seconds (s) for the total.

Press Ctrl+C to stop early and still see the statistics.

If a download fails, `pong` works like `ping` with a lost packet: it prints a line with the reason
and goes on with the next download. The statistics show how many downloads failed:

```
$ pong -c 3 https://example.com/large-image.jpg
PONG https://example.com/large-image.jpg: 3 downloads
5000000 bytes from example.com: seq=1 time=498.0 ms speed=80.3 Mbit/s
Download failed for seq=2: 404 Client Error: Not Found for url: https://example.com/large-image.jpg
5000000 bytes from example.com: seq=3 time=452.0 ms speed=88.5 Mbit/s

--- example.com pong statistics ---
3 downloads, 2 completed, 33.3% failed, 10000000 bytes received in 0.950 s
time min/avg/max/stddev = 452.0/475.0/498.0/23.0 ms
average speed = 84.2 Mbit/s
```

`pong` exits with code 0 if at least one download completed, and with code 1 if none did.

## License

BSD 3-Clause.
