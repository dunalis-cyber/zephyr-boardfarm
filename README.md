# zephyr-boardfarm

A lightweight board farm for Zephyr RTOS hardware: flash, run and test firmware on
real boards, remotely and automatically. Small enough for a single developer's
desk, structured enough to scale to a shared company lab.

## Goals

- **Lightweight.** One host, a USB hub and a few boards is a valid farm. No
  Kubernetes, no database server, no agent fleet to maintain.
- **Same tool at every scale.** A personal lab and an enterprise lab run the
  same code with a different configuration file. Growing means adding entries,
  not switching tools.
- **Zephyr-native.** Built around `west`, `twister` and the standard board
  runners (`pyocd`, `openocd`, `jlink`, `stm32cubeprogrammer`, ...), not a
  parallel toolchain.

## Getting started

Requires Linux, Python 3.12+, [uv](https://docs.astral.sh/uv/) and Node.js 22.18 or later.

```sh
git clone https://github.com/dunalis-cyber/zephyr-boardfarm.git
cd zephyr-boardfarm
uv sync                                        # install the project in .venv
(cd web && npm ci && npm run build)            # build the web UI
grep . /sys/bus/usb/devices/*-*/product        # find the location of your hub, e.g. 3-6
uv run boardfarm serve 3-6                     # start the server: API and web UI
```

Then open <http://localhost:8080>. A single process serves both the API and the UI; stop it with
Ctrl+C. Use `--port` to listen on another port.

Showing the boards needs no special rights. Switching the power of a port does, see below. The
commands in the rest of this page are written without `uv run`: add it, or activate `.venv`.

## USB ports

Boards are powered through a USB hub with per-port power switching, on Linux.
Tested hub: RSHTECH RSH-ST10C-6.

```sh
boardfarm usb list 3-6       # ports of the hub at 3-6, power state, what is plugged in
boardfarm usb cycle 3-6.3 2  # power hub 3-6.3 port 2 off then on (also: on, off)
```

The hub location is its name in `/sys/bus/usb/devices`. Switching needs write access to
the hub ports, which [udev/90-boardfarm.rules](udev/90-boardfarm.rules) grants to the
`plugdev` group, on the RSHTECH hub only:

```sh
sudo install -m 644 udev/90-boardfarm.rules /etc/udev/rules.d/
sudo udevadm control --reload
sudo udevadm trigger --action=bind --subsystem-match=usb
```

On the RSH-ST10C-6, the three 10 Gbps ports (hub `3-6` ports 1, 2 and 4 above) cut the
data lines but not the power. Plug boards into the seven 5 Gbps ports.

## Boards, names and tags

The model of a board is read from the name of the small disk its on-board probe exposes over
USB, without mounting it: `DIS_H573II` is a `stm32h573i_dk`. A board not known yet shows the raw
name; add it to `MODELS` in `src/zephyr_boardfarm/domain/board.py`. An external probe does not
know its board: use a tag.

A board can be given a name. It belongs to the serial number of the debug probe, so it follows
the board from port to port.

Tags are plain labels such as `STSAFE-A120`. They describe what USB cannot tell about a board,
for example an extension module. They belong to a board at a given place: the serial number of
its debug probe, and the hub and port it is plugged into. On another port, the same board has
its own tags.

The HTTP API shows the boards and edits their names and tags:

```sh
boardfarm serve 3-6  # hub boards are plugged into; also: --port, --db

curl localhost:8080/ports   # every port, empty ones included
curl localhost:8080/boards
curl -X PUT localhost:8080/boards/<serial>/name/Crypto%20bench%201  # DELETE .../name to forget it
curl -X PUT localhost:8080/boards/<serial>/3-6.3/2/tags/STSAFE-A120
curl -X DELETE localhost:8080/boards/<serial>/3-6.3/2/tags/STSAFE-A120
```

The API has no authentication and only answers on the machine it runs on. Names and tags are
kept in `~/.local/state/boardfarm/boards.db`.

## Web UI

`boardfarm serve` also shows the hub and its boards on <http://localhost:8080>, refreshed every
two seconds, and edits their names and tags. It is written in React. Build it again after
changing it or pulling a new version, or work on it with live reload:

```sh
cd web
npm run build  # into the Python package, which serves it
npm run dev    # live reload, using the API of a server running on port 8080
npm test
```

## Development

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```sh
uv sync                  # create .venv and install the project with dev tools
uv run boardfarm --version
uv run ruff check        # lint
uv run ruff format src tests  # format
uv run mypy              # type check (strict)
uv run pytest            # tests and doctests
```

## Contributing and AI usage

Using AI assistants (Claude Code, Copilot, etc.) on this project is allowed and
encouraged. Skills, rules and conventions are shipped with the repository to
help both humans and assistants follow the project's practices.

Two rules apply regardless of how the code was written:

- **You own what you push.** AI-generated code must be read, understood and
  tested by the person who pushes it. The assistant is a tool, not an author.
- **Keep PRs small.** Every pull request must be reviewable by a human in one
  sitting. Split large changes; a PR nobody can read is a PR nobody can review.
