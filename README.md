<div align="center">
  <img src="./docs/icon.svg" alt="Gemini Swarm Board" width="112" />
  <h1>Gemini Swarm Board — AGY-Style Agentic Harness</h1>
  <p>
    <strong>Desktop harness bergaya Antigravity (AGY) / Codex untuk <a href="https://github.com/AdikaRafi/gemini-omni"><code>gemini-omni</code></a> (Web2API): multi-conversation, Plugins &amp; Skills, Review Git diff, Files, Subagents, Background Tasks, Terminal, dan Browser — dengan tampilan macOS Sequoia HIG.</strong>
  </p>
  <p>
    <img src="https://img.shields.io/badge/Version-2.0.0-007AFF?style=flat-square" alt="v2.0.0" />
    <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows" />
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Electron-35-47848F?style=flat-square&logo=electron&logoColor=white" alt="Electron 35" />
    <img src="https://img.shields.io/badge/Transport-Web2API%20only-34C759?style=flat-square" alt="Web2API only" />
  </p>
</div>

---

## Preview

<p align="center">
  <img src="./docs/preview-harness.png" alt="Gemini Swarm Board — AGY-style 3-panel harness" width="900" />
</p>

> Screenshot di atas diambil dari versi harness 2.0 sebelum penyempurnaan terakhir (model picker Spacedive, menu klik kanan). Screenshot terbaru menyusul.

---

## Apa yang baru di 2.0

**Konsep berubah:** Swarm Board sekarang adalah **harness AGY-style yang 100% lewat Web2API** (`gemini-omni`). Jalur Windows UIA (*Win UI*, *Ghost Mode*, auto-ghost) **dihapus dari UI dan Electron** supaya satu jalur saja yang perlu dipahami.

| Area | Sebelumnya | Sekarang (2.0) |
| --- | --- | --- |
| Layout | Sidebar room + chat + inspector | 3 panel ala AGY: sidebar kiri, percakapan, **Right Workbench** 6 tab (dapat di-resize 280–680 px) |
| Sidebar | Daftar room | `+ New Conversation`, Automations, Plugins &amp; Skills, Web2API Accounts, grup **Pinned / Running / Idle** + waktu relatif |
| Menu percakapan | Arsip lewat tombol | **Klik kanan / tombol `⋯`**: Pin, Arsipkan, Hapus (dengan konfirmasi) |
| Plugins &amp; Skills | — | Daftar plugin/MCP dari `gemini-omni`, toggle aktif/nonaktif, pencarian skill FTS5, slash-command `/skill` di composer |
| Review | — | `git status` + unified diff per file + Revert per file |
| Files / Terminal | — | Tree + viewer file workspace, terminal PowerShell headless dengan output langsung |
| Browser | — | Panel browser (`<webview>` native di Electron, `iframe` di browser biasa) |
| Model picker | `<select>` | Popover gaya Spacedive: daftar model **dari katalog akun aktif**, bar Thinking *Cosmic Plasma* dan bar *Liquid-Chrome* untuk Auto, tampil di atas semua panel |
| Workspace | — | Folder per percakapan, dipilih lewat **File Explorer native** |
| Shortcut | — | Paket shortcut keyboard ala AGY (lihat di bawah) |
| Pesan pengguna | Tersimpan sebagai `coordinator` | Tersimpan sebagai `user` (bubble "Anda") |

Perubahan terkait di `gemini-omni` (Rust) dijelaskan di bagian [Perubahan di gemini-omni](#perubahan-di-gemini-omni).

---

## Fitur

### Sidebar kiri
- **+ New Conversation**: modal judul + pemilih folder workspace (File Explorer).
- **Automations**: jadwal prompt berkala per percakapan (disimpan lokal di `swarms/_automations.json`).
- **Plugins &amp; Skills**: sumber data dari admin API `gemini-omni` (`:8768`), token admin dibaca di sisi server — tidak pernah dikirim ke browser.
- **Pin / Arsip / Hapus** lewat klik kanan.

### Right Workbench (6 tab)
| Tab | Fungsi |
| --- | --- |
| **Review** | Daftar file berubah (`M/A/D/??`, `+n -n`), diff berwarna, tombol Revert |
| **Files** | Tree folder workspace + viewer file (maks 512 KB, direktori berat seperti `node_modules`/`target`/`.git` disembunyikan) |
| **Agents** | Subagent/worker, Spawn / Stop, file lock aktif |
| **Tasks** | Job latar belakang `gemini-omni` (ProcessSupervisor) + sesi terminal, tombol Stop/Kill |
| **Terminal** | Jalankan perintah PowerShell di workspace, output ditampilkan per sesi |
| **Browser** | Address bar, back/forward/reload, buka di browser eksternal |

### Model &amp; Thinking
- Daftar model mengikuti akun yang tersambung (`/api/gateway/status`), jadi model yang tidak tersedia di tier akun Anda tidak ditampilkan.
- Model biasa: slider Thinking `Low / Med / High` dengan animasi plasma.
- `Auto Smart`: bar metalik (Liquid-Chrome) terkunci, thinking diatur otomatis.

### Keyboard shortcut
| Shortcut | Aksi |
| --- | --- |
| `Ctrl+N` | New Conversation |
| `Ctrl+K` | Cari percakapan |
| `Ctrl+B` / `Ctrl+Shift+B` | Toggle sidebar kiri / Workbench kanan |
| `Ctrl+1` … `Ctrl+6` | Pindah tab Workbench |
| ``Ctrl+` `` | Fokus Terminal |
| `Ctrl+Shift+P` / `A` / `O` / `D` | Plugins &amp; Skills / Automations / Pilih Workspace / Dark mode |
| `Alt+←` / `Alt+→` | Riwayat percakapan |
| `Ctrl+/` | Daftar shortcut |
| `Esc` | Tutup modal / popover / menu |

### Desain
macOS Sequoia HIG (Light &amp; Dark) dengan prinsip `emil-design-eng`: tanpa `transition: all`, tanpa `scale(0)`, tanpa `ease-in`, `:active { scale(0.97) }`, hover dibungkus `@media (hover: hover) and (pointer: fine)`, dan `prefers-reduced-motion` dihormati. Pindah room/tab dibuat instan (0 ms).

---

## Keamanan

- Server dashboard hanya bind ke `127.0.0.1`.
- Endpoint workspace (`/api/workspace/*`) hanya melayani path **di dalam folder workspace** yang dipilih; percobaan `../` ditolak dengan `403`.
- `swarms/`, `.env`, dan token tidak ikut di-commit (lihat `.gitignore`).
- **Terminal menjalankan perintah apa pun dengan hak akses akun Windows Anda.** Jangan expose port `8765` ke jaringan atau tunnel.

---

## Instalasi

### 1. Clone &amp; install CLI harness
```powershell
git clone https://github.com/iqsanazhr/gemini-swarm-board.git
cd gemini-swarm-board
pip install -e .\agent-harness --no-build-isolation --no-deps
```

### 2. Salin script &amp; aset ke `bridge-mcp`
Aplikasi memuat script dari `~\.gemini\config\skills\bridge-mcp\scripts`:
```powershell
$dst = "$env:USERPROFILE\.gemini\config\skills\bridge-mcp\scripts"
New-Item -ItemType Directory -Force -Path "$dst\assets\avatars" | Out-Null
Copy-Item ".\bridge-scripts\*.py" $dst -Force
Copy-Item ".\bridge-scripts\assets\avatars\*" "$dst\assets\avatars\" -Force
```
> Setelah mengubah script di repo ini, salin ulang ke folder di atas — Electron tidak membaca langsung dari repo.

### 3. Siapkan `gemini-omni`
Pasang rilis `gemini-omni` dan jalankan sekali agar `%LOCALAPPDATA%\GeminiOmni` (berisi `admin-token.txt`) terbentuk. Untuk build `.exe` yang membawa daemon sendiri, letakkan binary di `electron-app\bin\gemini-omni.exe` (folder ini di-ignore git).

### 4. Build aplikasi desktop (opsional)
```powershell
cd electron-app
npm install
npm run build:exe
```
Hasil: `electron-app\dist\Gemini-Swarm-Board.exe` (portable). Tutup aplikasi yang sedang berjalan sebelum build, karena file output akan terkunci.

---

## Penggunaan

1. Jalankan `Gemini-Swarm-Board.exe`, atau tanpa Electron:
   ```powershell
   python "$env:USERPROFILE\.gemini\config\skills\bridge-mcp\scripts\swarm_dashboard.py" --open
   ```
2. Pastikan indikator **Web2API** di pojok kanan atas hijau dan akun Gemini sudah tersambung di `gemini-omni` (`http://127.0.0.1:8768/`).
3. Klik **+ New Conversation**, pilih folder proyek, lalu kirim tugas. Gunakan `/nama-skill` di composer untuk memanggil skill.

### Unit test
```powershell
$env:PYTHONPATH = "$PWD\agent-harness;$PWD\bridge-scripts"
python -m unittest discover -s ".\agent-harness\cli_anything\gemini_desktop\tests" -p "test_*.py" -v
```
29 test lulus pada rilis ini. Endpoint harness baru (workspace, terminal, automations, pin) belum punya test di repo ini.

---

## Perubahan di gemini-omni

Fix untuk error `auth_error` yang muncul setiap kali chat (disimpan sebagai patch di [`docs/gemini-omni/`](./docs/gemini-omni/)):

- **Tidak lagi menandai akun `auth_error` hanya karena HTTP 401/403 di jalur GraphQL** — request kini jatuh ke `StreamGenerate` dulu.
- **`X-Goog-AuthUser` dikirim saat mengambil XSRF** (akun multi-slot `u/3`, `u/5`).
- **Keep-alive `RotateCookies` tiap 5 menit** + merge `Set-Cookie` ke `omni.db`; watchdog `/executeQuery` yang memicu 401 palsu dimatikan.
- UI admin (`web/`) didesain ulang ke macOS Sequoia HIG.

> Catatan: akun yang cookie-nya memang sudah kedaluwarsa di sisi Google tetap perlu login ulang / sync cookie.

---

## Struktur

```text
gemini-swarm-board/
├── README.md
├── CHANGELOG.md
├── agent-harness/            # CLI + unit test
├── bridge-scripts/
│   ├── swarm_board.py        # papan pesan, workspace, pin/arsip
│   ├── swarm_dashboard.py    # HTTP server :8765 + proxy gemini-omni
│   ├── swarm_dashboard_ui.py # UI AGY-style (HTML/CSS/JS satu file)
│   ├── swarm_harness_api.py  # workspace, git review, terminal, automations
│   ├── web2api_worker.py     # worker headless Web2API
│   └── assets/avatars/
├── electron-app/             # shell desktop (main.js, preload.js)
├── docs/                     # ikon, preview, patch gemini-omni
└── skills/
```

## Batasan yang diketahui

- Hanya Windows 10/11.
- Panel Browser di mode web biasa memakai `iframe`, sehingga situs yang melarang framing (termasuk admin UI `gemini-omni`) tidak tampil — gunakan tombol buka eksternal, atau jalankan lewat Electron.
- Tombol Spawn/Stop subagent dan Automations menyimpan data, tetapi eksekusi terjadwal Automations belum dijalankan oleh scheduler latar belakang.
- Modul `cli-anything-gemini-desktop` (UIA) masih ada di repo sebagai CLI mandiri, namun tidak lagi dipakai UI.
