# Laptop setup

Last updated: 2026-11-02 · Owner: Developer Experience team

Engineers get a Lenovo ThinkPad (Windows 11) or a MacBook Air, chosen by the team. Both are set up the same way.

## Tools to install

- Windows: turn on WSL 2 and install Ubuntu 24.04. Do all development inside WSL.
- `uv` for Python. We use Python 3.13 everywhere. Do not install Python from python.org.
- Node 24 LTS through `fnm`.
- Docker Desktop is not licensed for us. Use Rancher Desktop instead.
- The company VPN client (see [VPN](vpn.md)).

## Get the code

1. Clone `paynow/paynow-dev`. It has the setup scripts for every service.
2. Run `make bootstrap`. It installs the right versions of every tool.
3. Run `make doctor`. Every line should say OK. If one says FAIL, post the full output in #it-help.

## Common problems

- `make doctor` says "VPN: FAIL": connect the VPN first; the package mirror is internal.
- Rancher Desktop will not start on Windows: turn on "Virtual Machine Platform" in Windows features and restart.
