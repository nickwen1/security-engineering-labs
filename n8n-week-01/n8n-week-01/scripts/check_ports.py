"""Read only selected Podman metadata and port mappings. No network requests."""
import argparse
import re
import subprocess
import sys

METADATA = "{{.State.Running}}|{{.HostConfig.NetworkMode}}|{{.Pod}}"
MAPPING = re.compile(r"(\d+)/(\w+)\s+->\s+(\[[^\]]+\]|[^\s]+):(\d+)")


def assess(role, state, output):
    """Return a status and a reason without printing local host information."""
    fields = state.strip().split("|")
    if len(fields) != 3 or fields[0] != "true":
        return "REVIEW", "Container not running or metadata unavailable"
    mode, pod = fields[1:]
    if mode == "host":
        return "FAIL", "Host networking bypasses the port policy"
    if pod or not mode or mode.startswith(("container", "ns:", "<")):
        return "REVIEW", "Review pod, shared namespace or unknown network mode"

    mappings = output.strip().splitlines()
    if role == "memory":
        if mappings:
            return "FAIL", "Memory database has a published port"
        return "PASS", "No host port published for memory"

    if not mappings:
        return "REVIEW", "No editor mapping found. Check your access path"
    for line in mappings:
        match = MAPPING.fullmatch(line.strip())
        if not match:
            return "REVIEW", "Unrecognized Podman output"
        port, protocol, host, public = match.groups()
        if (port, protocol) != ("5678", "tcp") or host not in ("127.0.0.1", "[::1]", "::1"):
            return "FAIL", "Unexpected published service or non-loopback editor"
        if not (0 < int(public) < 65536):
            return "REVIEW", "Invalid host port"
    return "PASS", "Only editor TCP 5678 is published, on loopback"


def podman(*args):
    # A list of arguments avoids shell interpretation. Never request full inspect JSON.
    result = subprocess.run(["podman", *args], capture_output=True, text=True,
                            check=True, timeout=12)
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--editor", required=True, help="n8n container name")
    parser.add_argument("--memory", required=True, help="PostgreSQL container name")
    args = parser.parse_args()
    if args.editor == args.memory or not all(
            re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name)
            for name in (args.editor, args.memory)):
        parser.error("Provide two distinct container names from podman ps")

    statuses = []
    for role, name in (("editor", args.editor), ("memory", args.memory)):
        try:
            state = podman("container", "inspect", "--format", METADATA, name)
            result, reason = assess(role, state, podman("port", name))
        except (OSError, subprocess.SubprocessError, UnicodeError):
            result, reason = "REVIEW", "Check Podman, machine state and container name"
        print(f"{role:7} {result:6} {reason}")
        statuses.append(result)
    if "FAIL" in statuses:
        return 1
    return 2 if "REVIEW" in statuses else 0


if __name__ == "__main__":
    sys.exit(main())
