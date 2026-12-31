# Abraxos

Bootstrap and installation layer for the FARB-OS ecosystem. Builds bootable
media (USB stick, ISO) that runs the [Colorverse](../Colorverse) simulation
as PID 1, and provides a transition interface to run the world inside an
existing operating system.

## Components

| File | Purpose |
|------|---------|
| `Gate.py` | Consent gate: ledger-based permissions for boot and installation actions |
| `Keim.py` | First-boot attestation on real hardware: anchors memory, optional systemd user service |
| `Bootsatz.py` | Builds bootable media: kernel + initramfs, Colorverse as PID 1, no login. Requires Gate consent. |
| `Boden.py` | Optional disk installation (requires triple-word confirmation + Gate consent, all logged) |
| `Uebergang.py` | Runs the Colorverse world inside an existing OS (Linux/macOS/Windows, stdlib only, no root) |

## Gate (Consent)

All boot and installation actions require prior consent via the Gate:

- `Bootsatz.py` asks for consent before building bootable media (channel: `bootsatz-bauen`)
- `Boden.py` asks for triple-word confirmation + Gate consent before disk installation
- `Keim.py` asks before installing a systemd service

Consent is stored in `vereinbarungen.json` (ledger) and all attempts are logged in `gate_log.json`.

## Usage

```bash
# Build bootable initramfs + kernel (test in qemu)
sudo python3 Bootsatz.py

# Build hybrid ISO
sudo python3 Bootsatz.py --iso

# Build USB stick image (prints the dd command — the OS never writes to a device itself)
sudo python3 Bootsatz.py --usb

# Run the world inside your current OS
python3 Uebergang.py

# Run with a shared ground (USB mount) so two worlds see the same archive
python3 Uebergang.py --boden /media/stick
```

## Requirements

- Python 3 (stdlib only)
- For bootable media: root/sudo, a Linux kernel, and qemu for testing
- The Colorverse world cloned as a sibling directory (path in `config.py`)

## How it fits

Abraxos does not contain the Colorverse simulation. It borrows it from a
sibling clone at build time and layers its own config underneath. The bootable
media produced here runs the world as an operating system; `Uebergang.py`
runs the same world as a process inside your existing OS. Both share the same
archive when pointed at the same ground.

## USB branches

- `main` — the ground all worlds breathe on
- `usb/voll` — full image: kernel, Python, world, terminal, sound, transition
- `usb/minimal` — planned: world and archive only, no sound or fullscreen terminal

New versions branch from `main`, are slimmed down, and returned as PRs.
