---
name: cli-anything-gemini-desktop
description: >-
  Agent-native Windows UI Automation CLI harness for Google Gemini Desktop
  (status, launch with --force-renderer-accessibility, list chats, new-chat,
  switch chat, send prompt, read visible text, and toast notify) with --json
  output and REPL mode.
---

# `cli-anything-gemini-desktop`

CLI bergaya `HKUDS/CLI-Anything` yang membungkus **Google Gemini Desktop** menggunakan **Windows UI Automation (`uiautomation 2.x`)** dan flag resmi Chromium `--force-renderer-accessibility`. Tidak menyentuh `app.asar`, `Config\keystore`, atau named pipe internal.

## Cara Menjalankan

```powershell
python -m cli_anything.gemini_desktop.gemini_desktop_cli --json status
python -m cli_anything.gemini_desktop.gemini_desktop_cli --json launch --force-restart
python -m cli_anything.gemini_desktop.gemini_desktop_cli --json chats
python -m cli_anything.gemini_desktop.gemini_desktop_cli --json new-chat --prompt "Halo" --dry-run
python -m cli_anything.gemini_desktop.gemini_desktop_cli --json switch --title "Update AGY"
python -m cli_anything.gemini_desktop.gemini_desktop_cli --json send --text "Lanjut" --dry-run
python -m cli_anything.gemini_desktop.gemini_desktop_cli --json read-visible
python -m cli_anything.gemini_desktop.gemini_desktop_cli --json notify --title "Swarm" --message "Selesai"
```

Atau jalankan launcher:
`C:\Users\zbook\.gemini\antigravity\scratch\gemini-desktop-swarm\launch-gemini-a11y.cmd`

## Integrasi `/swarm`

Terhubung langsung ke 11 tool `agy_swarm_*` di `agy_omni_mcp.py` (`bridge-mcp-agy`), menggunakan papan pesan bersama `board.jsonl` + Windows `msvcrt` lock di `~/.gemini/antigravity/scratch/swarms/<swarm_id>/`.
