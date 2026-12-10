#!/usr/bin/env python3
import sys
import threading

def show_mod_input():
    for line in sys.stdin:
        print(f"\n[mod input] {line}", end="", file=sys.stderr, flush=True)


threading.Thread(target=show_mod_input, daemon=True).start()

try:
    with open("/dev/tty", "r+", buffering=1) as terminal:
        while True:
            terminal.write("[your response] ")
            terminal.flush()
            line = terminal.readline()
            if not line:  # terminal closed
                break
            sys.stdout.write(line)
            sys.stdout.flush()
except OSError as e:
    print(f"Could not open terminal: {e}", file=sys.stderr)
    sys.exit(1)
