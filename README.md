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

## Development

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```sh
uv sync                  # create .venv and install the project with dev tools
uv run boardfarm --version
uv run ruff check        # lint
uv run ruff format       # format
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
