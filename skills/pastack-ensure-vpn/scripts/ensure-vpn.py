#!/usr/bin/env python3
"""Read-only check that private hosts reached through a tailnet subnet router answer.

Exit codes:
  0  every host answers (any HTTP status)
  1  other failure (bad config, missing tools)
  2  needs a human: Tailscale stopped, router offline, or router's tunnel down
  3  a host is not covered by any route the router advertises

Config, both outside any repo:
  ~/.config/ensure-vpn/hosts   one hostname per line (# comments allowed)
  ~/.config/ensure-vpn/config  KEY=value lines: ROUTER=<tailnet device name>,
                               STATUS_URL=<router status page, optional>,
                               NETWORK=<VPN network the hosts need, optional>
"""
import ipaddress
import json
import os
import shutil
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("ENSURE_VPN_CONFIG_DIR", Path.home() / ".config" / "ensure-vpn"))
MAC_TAILSCALE = "/Applications/Tailscale.app/Contents/MacOS/Tailscale"


def read_lines(path):
    if not path.exists():
        return []
    return [l.split("#", 1)[0].strip() for l in path.read_text().splitlines() if l.split("#", 1)[0].strip()]


def read_config():
    config = {}
    for line in read_lines(CONFIG_DIR / "config"):
        if "=" in line:
            key, value = line.split("=", 1)
            config[key.strip()] = value.strip()
    return config


def probe(host):
    """Returns the HTTP status code as a string; '000' means no answer."""
    r = subprocess.run(
        ["curl", "-s", "-o", "/dev/null", "-m", "8", "-w", "%{http_code}", f"https://{host}/"],
        capture_output=True, text=True,
    )
    return r.stdout.strip() or "000"


def resolve(host):
    try:
        return sorted({a[4][0] for a in socket.getaddrinfo(host, 443, socket.AF_INET)})
    except socket.gaierror:
        return []


def tailscale_bin():
    found = shutil.which("tailscale")
    if found:
        return found
    return MAC_TAILSCALE if os.path.exists(MAC_TAILSCALE) else None


def tailscale(ts, *args):
    r = subprocess.run([ts, *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def find_router(status, name):
    for peer in (status.get("Peer") or {}).values():
        dns_first = (peer.get("DNSName") or "").split(".")[0]
        if name in (peer.get("HostName"), dns_first):
            return peer
    return None


def covered(ips, prefixes):
    nets = [ipaddress.ip_network(p) for p in prefixes]
    return any(ipaddress.ip_address(ip) in n for ip in ips for n in nets if n.version == 4)


def router_network(status_url):
    """The VPN network the router holds, from its status page's /api/status; None if unknown."""
    try:
        with urllib.request.urlopen(status_url.rstrip("/") + "/api/status", timeout=4) as r:
            return (json.load(r).get("status") or {}).get("network")
    except (OSError, ValueError):
        return None


def main():
    hosts = sys.argv[1:] or read_lines(CONFIG_DIR / "hosts")
    if not hosts:
        print(f"No hosts to check. List them in {CONFIG_DIR / 'hosts'} or pass them as arguments.")
        return 1
    config = read_config()
    router_name = config.get("ROUTER")
    status_url = config.get("STATUS_URL")
    see_status = f" Status page: {status_url}" if status_url else ""

    failing = [h for h in hosts if probe(h) == "000"]
    if not failing:
        print(f"OK: {', '.join(hosts)} answer.")
        return 0

    ts = tailscale_bin()
    if not ts:
        print(f"No answer from {', '.join(failing)}, and this machine has no Tailscale CLI. "
              "If this is a container, the host's routing decides; ask a human to check the host.")
        return 2

    code, out = tailscale(ts, "status", "--json")
    status = json.loads(out) if out.strip() else {}
    if code != 0 or status.get("BackendState") != "Running":
        print("Tailscale is not running on this machine. Ask a human to start it.")
        return 2

    _, prefs = tailscale(ts, "debug", "prefs")
    if prefs.strip() and not json.loads(prefs).get("RouteAll", False):
        print("Subnet routes were off; turning on accept-routes.")
        tailscale(ts, "set", "--accept-routes=true")
        failing = [h for h in failing if probe(h) == "000"]
        if not failing:
            print(f"OK after accepting routes: {', '.join(hosts)} answer.")
            return 0

    if not router_name:
        print(f"No answer from {', '.join(failing)}. Set ROUTER=<device> in {CONFIG_DIR / 'config'}.")
        return 1
    router = find_router(status, router_name)
    if not router or not router.get("Online"):
        print(f"The router '{router_name}' is offline on the tailnet. Ask a human to start it.")
        return 2

    # Checked before routes: on another network the router shares that network's routes instead.
    expected = config.get("NETWORK")
    current = router_network(status_url) if status_url and expected else None
    if current and current != expected:
        print(f"'{router_name}' is on the VPN network '{current}', not '{expected}', so these hosts are out of reach. "
              f"Ask a human to switch it back.{see_status}")
        return 2

    routes = router.get("PrimaryRoutes") or []
    unrouted = [h for h in failing if not covered(resolve(h), routes)]
    if unrouted:
        for h in unrouted:
            print(f"{h} ({', '.join(resolve(h)) or 'does not resolve'}) is not in any route "
                  f"'{router_name}' shares. The VPN does not cover it; report it to whoever owns the routes.")
        return 3

    print(f"'{router_name}' is online and shares the route, but {', '.join(failing)} do not answer: "
          f"its tunnel is down or its VPN session expired. The router retries on its own every few minutes; "
          f"if it keeps failing, a human must sign in again on the router.{see_status}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
