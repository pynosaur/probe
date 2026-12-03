# probe

Check whether TCP ports are open, closed, or filtered. Probe completes one ordinary TCP handshake per port and reports the state and how long it took. No raw sockets, no root. Pure Python, stdlib only.

Version: 0.1.0

## Install

```bash
pget install probe
```

## Usage

```bash
probe localhost 8080            # Is my dev server up?
probe example.com 80 443        # Two ports
probe 192.168.1.1 22,80,443     # Comma separated list
probe localhost 8000-8010       # A range
probe -t 0.3 10.0.0.5 5432      # Short timeout
probe db.local 5432 && ./migrate   # Gate a script on a port
```

## Options

```
-h, --help        Show help message
-v, --version     Show version information
-t SECONDS        Timeout per port (default: 1.0)
```

## Output

One line per port: port/tcp, state, elapsed milliseconds. States are open (handshake completed), closed (connection refused), filtered (no answer before the timeout) and unreachable (no route). Exit code 0 when every port is open, 1 when any is not, 2 on invalid input or DNS failure.

## Notes

- Ports are checked one at a time, in ascending order.
- Only probe hosts you own or are allowed to test.
- Born from pyng -T and sock test: one handshake, one answer.

## Tests

```bash
python -m unittest discover -s test -v
```
