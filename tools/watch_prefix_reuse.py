#!/usr/bin/env python3
"""Watch how much of each prompt llama-server reuses from its cache.

An agent session sends the whole conversation on every request. llama-server keeps
the previous prompt's KV cache and evaluates only the part after the longest prefix
the new prompt shares with it, so a request costs what was appended, unless something
rewrote earlier context. This tool shows which: it polls each model port's ``/slots``
endpoint (on by default; ``--no-slots`` turns it off), and when a slot finishes a task
it prints one row with the prompt size, the reused prefix
(``n_prompt_tokens_cache``), the tokens evaluated, and the reused share. A row with a
low share after the first request of a session marks a prefix breaker. Ctrl-C prints
a per-port summary.

The same numbers reach the client as ``usage.prompt_tokens_details.cached_tokens``,
but Crush passes them only to its telemetry event, which the client image disables,
so the server is the place to read them.

Run where the model ports answer: on the Mac, or on the Linux host or in the client
container while the SSH forward is up. Usage::

    python3 tools/watch_prefix_reuse.py [--host 127.0.0.1] [--ports 8080 8081 ...]
        [--interval 0.5]

With no ``--ports`` it watches 8080-8087, the server's fixed model ports, and skips
the ones that do not answer.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Sequence

DEFAULT_PORTS: list[int] = list(range(8080, 8088))


@dataclasses.dataclass(frozen=True)
class TaskRow:
    """One finished task, as a slot reports it.

    Attributes:
        port: The model port.
        slot: The slot id.
        task: The task id.
        prompt: Tokens in the prompt.
        cached: Tokens reused from the cache.
        processed: Tokens evaluated.
    """

    port: int
    slot: int
    task: int
    prompt: int
    cached: int
    processed: int

    def reuse_percent(self) -> float:
        """Return the reused share of the prompt, in percent.

        Returns:
            ``cached / prompt * 100``, or 0 for an empty prompt.
        """
        return 100.0 * self.cached / self.prompt if self.prompt else 0.0


def fetch_slots(host: str, port: int) -> list[dict[str, object]] | None:
    """Return a port's ``/slots`` array, or None when it does not answer.

    Args:
        host: The server host.
        port: The model port.

    Returns:
        The decoded slot objects, or None on a connection error or a non-JSON reply.
    """
    url: str = f"http://{host}:{port}/slots"
    try:
        with urllib.request.urlopen(url, timeout=2) as response:
            payload: object = json.load(response)
    except (urllib.error.URLError, OSError, ValueError):
        return None
    match payload:
        case list():
            return [slot for slot in payload if isinstance(slot, dict)]
        case _:
            return None


def finished_task(port: int, slot: dict[str, object]) -> TaskRow | None:
    """Return the slot's last task when it has one and is idle.

    Args:
        port: The model port.
        slot: One object from ``/slots``.

    Returns:
        The task row, or None while the slot is busy or has never run a task.
    """
    match slot:
        case {
            "is_processing": False,
            "id": int(slot_id),
            "id_task": int(task_id),
            "n_prompt_tokens": int(prompt),
            "n_prompt_tokens_cache": int(cached),
            "n_prompt_tokens_processed": int(processed),
        }:
            return TaskRow(port, slot_id, task_id, prompt, cached, processed)
        case _:
            return None


def print_row(row: TaskRow) -> None:
    """Print one task row.

    Args:
        row: The finished task.
    """
    print(
        f"{time.strftime('%H:%M:%S')}  port {row.port}  slot {row.slot}  "
        f"task {row.task:>6}  prompt {row.prompt:>7}  cached {row.cached:>7}  "
        f"evaluated {row.processed:>7}  reused {row.reuse_percent():5.1f}%",
        flush=True,
    )


def print_summary(rows: Sequence[TaskRow]) -> None:
    """Print per-port totals over the watched tasks.

    Args:
        rows: Every task row seen.
    """
    print("\nsummary (first task per slot included):")
    for port in sorted({row.port for row in rows}):
        port_rows: list[TaskRow] = [row for row in rows if row.port == port]
        prompt: int = sum(row.prompt for row in port_rows)
        cached: int = sum(row.cached for row in port_rows)
        share: float = 100.0 * cached / prompt if prompt else 0.0
        print(
            f"  port {port}: {len(port_rows)} tasks, {prompt} prompt tokens, "
            f"{cached} reused ({share:.1f}%), {prompt - cached} evaluated",
        )


def watch(host: str, ports: Sequence[int], interval: float) -> list[TaskRow]:
    """Poll the ports until interrupted, printing each newly finished task.

    Args:
        host: The server host.
        ports: The model ports to watch.
        interval: Seconds between polls.

    Returns:
        Every task row printed.
    """
    seen: set[tuple[int, int, int]] = set()
    rows: list[TaskRow] = []
    try:
        while True:
            for port in ports:
                for slot in fetch_slots(host, port) or []:
                    row: TaskRow | None = finished_task(port, slot)
                    if row is not None and (row.port, row.slot, row.task) not in seen:
                        seen.add((row.port, row.slot, row.task))
                        rows.append(row)
                        print_row(row)
            time.sleep(interval)
    except KeyboardInterrupt:
        return rows


def main(argv: Sequence[str]) -> int:
    """Parse the arguments, find the live ports and watch them.

    Args:
        argv: The command-line arguments, without the program name.

    Returns:
        0 after Ctrl-C, 1 when no port answers.
    """
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--ports", type=int, nargs="+", default=DEFAULT_PORTS)
    parser.add_argument("--interval", type=float, default=0.5)
    args: argparse.Namespace = parser.parse_args(argv)
    live: list[int] = [
        port for port in args.ports if fetch_slots(args.host, port) is not None
    ]
    if not live:
        print(
            f"no /slots endpoint answers on {args.host}:{args.ports}",
            file=sys.stderr,
        )
        return 1
    print(
        f"watching {', '.join(map(str, live))} on {args.host}; Ctrl-C for the summary",
    )
    print_summary(watch(args.host, live, args.interval))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
