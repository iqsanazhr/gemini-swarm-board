# Changelog

## 2.0.0 — 2026-12-20

### Added
- **AGY-Style 3-Panel Harness UI** (`bridge-scripts/swarm_dashboard_ui.py`): macOS Sequoia HIG (Light & Dark), mengikuti aturan `/emil-design-eng`.
- **Right Resizable Workbench (6 tab)**: `Review` (Git status, unified diff, single-file revert), `Files` (tree & code viewer), `Agents` (subagents + file locks), `Tasks` (ProcessSupervisor jobs + terminal tasks), `Terminal` (PowerShell headless), dan `Browser` (`<webview>` native di Electron).
- **Backend Harness API** (`bridge-scripts/swarm_harness_api.py` & `swarm_dashboard.py`): workspace explorer dengan path traversal guard (`403`), Git diff/revert, interactive terminal runner, dan automations store.
- **Plugins & Skills (FTS5)**: proxy ke `gemini-omni` (`:8768`) + slash-command `/skill` autocomplete di composer.
- **Spacedive 1:1 Model Picker Popover**: daftar model dinamis dari katalog akun aktif, **Cosmic Plasma Thinking Bar**, dan **Liquid-Chrome Auto Bar** (`z-index: 9999` portal).
- **Conversation Context Menu**: klik kanan atau ikon `⋯` di sidebar kiri untuk **Pin**, **Arsipkan**, dan **Hapus**.
- **Native File Explorer Folder Picker**: dialog `pickFolder()` di Electron dan `/api/workspace/browse` di mode web.
- **Keyboard Shortcuts ala AGY**: `Ctrl+N`, `Ctrl+K`, `Ctrl+B`, `Ctrl+Shift+B`, `Ctrl+1..6`, ``Ctrl+` ``, `Ctrl+Shift+P/A/O/D`, `Alt+←/→`, `Ctrl+/`, `Esc`.
- **Bundled `gemini-omni.exe`**: dikonfigurasi lewat `electron-app/package.json` (`extraResources`) dan otomatis menyala paralel saat aplikasi dibuka.

### Changed
- **100% Web2API-only**: jalur Windows UIA / Ghost Mode dihapus dari UI dan Electron.
- Pesan pengguna dari composer kini tersimpan sebagai `sender: "user"` (bubble "Anda"), bukan `coordinator`.
- Fallback avatar worker diperbaiki ke `writer.png` (bukan `coordinator.png`).

### Fixed
- Patch `gemini-omni` (`docs/gemini-omni/gemini-omni-v2.patch`): mencegah false-positive `auth_error` di jalur GraphQL, mengirim `X-Goog-AuthUser` saat ambil XSRF, menambah keep-alive `RotateCookies` 5 menit + merge `Set-Cookie`, dan redesign UI admin `:8768` ke macOS Sequoia HIG.
