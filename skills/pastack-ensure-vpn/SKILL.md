---
name: pastack-ensure-vpn
description: Read-only reachability check for private dev and test hosts reached through a shared tailnet subnet router. Use before any work that calls those hosts (ephemeral dev environments, internal dev tools, test clusters), and when a request to one of them times out.
---

# Ensure VPN

Private dev and test hosts answer only VPN traffic. One router device on the tailnet holds the VPN tunnel and shares its routes; this machine reaches the hosts by accepting those routes. This skill checks that path. It never repairs the tunnel itself.

## Steps

1. Run `python3 <this skill's folder>/scripts/ensure-vpn.py`. With no arguments it checks the hosts in `~/.config/ensure-vpn/hosts`; pass hostnames to check others. Done when it exits.
2. Act on the exit code:

| Exit | Meaning | What you do |
|---|---|---|
| 0 | Every host answers | Continue the task. |
| 2 | Needs a human: Tailscale stopped, router offline, router's tunnel down, or its VPN session expired | Relay the printed message word for word and stop the host work. Do not retry in a loop. |
| 3 | A host is outside every route the router shares | Report the host and its IPs. The routes belong to whoever runs the VPN; continue with work that doesn't need that host. |
| 1 | Bad config or missing tools | Show the output and ask the user. |

The step is done when you've continued (0) or told the user what the script printed (1, 2, 3).

## Hard rules

These keep one tunnel, on the router, as the only path:

- Run no VPN client on this machine: no WireGuard, no VPN CLI, no VPN desktop app. Two paths for the same prefixes conflict.
- Never sign in to SSO for the VPN, and never set a Tailscale exit node.
- The only change the script may make is turning on Tailscale's accept-routes.

## Telling network from auth

A timeout (HTTP `000`) is the network: run this check. Any HTTP status, including `401` or `403`, means the network works and the problem is the session or permissions on that host. Fix the network first, then the credentials.

## Setup on a new machine

- `~/.config/ensure-vpn/hosts`: one key hostname per line.
- `~/.config/ensure-vpn/config`: `ROUTER=<router's tailnet device name>`, and optionally `STATUS_URL=<router status page>` and `NETWORK=<VPN network the hosts need>`. With both, exit 2 names the network the router is on when it isn't that one.
- Tailscale with accept-routes on (on macOS, "Use Tailscale subnets").

Keep these files outside any repository: they name private hosts.
