<div align="center">
  <img src="https://www.gstatic.com/images/branding/productlogos/gemini_2026/v1/web-96dp/logo_gemini_2026_color_2x_web_96dp.png" alt="Gemini Logo" width="110" />
  <h1>Gemini Swarm Board Harness</h1>
  <p>
    <strong>Harness multi-agent <code>/swarm</code> 100% murni untuk Google Gemini Desktop (mode <code>Tugas</code>) — dilengkapi CLI Windows UIA (<code>CLI-Anything</code>), papan pesan bersama, Ghost Mode, Live Dashboard bergaya macOS, dan Electron <code>.exe</code>.</strong>
  </p>
  <p>
    <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Platform Windows 10/11" />
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/Electron-35-47848F?style=flat-square&logo=electron&logoColor=white" alt="Electron 35" />
    <img src="https://img.shields.io/badge/Target-Gemini%20Desktop-8E75B2?style=flat-square&logo=google-gemini&logoColor=white" alt="Target Gemini Desktop" />
    <img src="https://img.shields.io/badge/Requires-bridge--mcp--agy-10B981?style=flat-square" alt="Requires bridge-mcp-agy" />
  </p>
</div>

---

## 📸 Preview

<p align="center">
  <img src="./docs/preview.png" alt="Gemini Swarm Board macOS-style Dashboard" width="900" />
</p>

<p align="center">
  <img src="./docs/characters.png" alt="Swarm Agent 3D Avatars" width="700" />
</p>

---

## ⚠️ Prasyarat Wajib: Install `bridge-mcp-agy` (AGY Omni MCP) Dulu!

Harness ini **membutuhkan** [`iqsanazhr/bridge-mcp-agy`](https://github.com/iqsanazhr/bridge-mcp-agy) agar setiap sesi worker di **Gemini Desktop** dapat memanggil tool `agy_swarm_*`, membaca/mengedit file lokal, dan berkomunikasi melalui papan pesan bersama.

```powershell
git clone https://github.com/iqsanazhr/bridge-mcp-agy.git "$env:USERPROFILE\.gemini\config\plugins\bridge-mcp-agy"
```

1. Reload atau buka **Customizations > Plugins** di Antigravity.
2. Pastikan **`ngrok`** sudah terautentikasi (`ngrok config add-authtoken <TOKEN_ANDA>`) dan **Python 3.10+** + **Node.js** sudah terpasang.
3. Jalankan bridge lalu salin **MCP Server URL** (berakhiran `/mcp`), kemudian sambungkan di **Gemini Desktop / Web > Settings > Connected Apps > Add a custom app**.

---

## ✨ Features

- **100% Gemini Desktop Mode `Tugas`**: Spawn & koordinasikan multi-agent tanpa `agy` CLI, tanpa `gemini` CLI, dan tanpa API key tambahan.
- **`cli-anything-gemini-desktop` (Windows UIA CLI `--json`)**: Kontrol semantik berbasis `--force-renderer-accessibility` + `TogglePattern` untuk `Obrolan`/`Tugas`, deteksi versi `app-*` dinamis, dan **Ghost Mode** (`alpha=1`, klik tembus, `HWND_BOTTOM`).
- **Shared Swarm Board (`swarm_board.py`)**: Papan pesan append-only (`board.jsonl`), `#seq`, `@mention`, tag `[done]` / `[blocker]`, exclusive lock Windows (`msvcrt.locking`), live task checklist (`agy_swarm_task`), auto-capture `chat_title` + `agy_swarm_followup`, archive/delete room, dan opsi isolasi **`git worktree`** untuk author paralel.
- **Live Dashboard Bergaya macOS (`127.0.0.1:8765`)**: Single-file SPA + Server-Sent Events (SSE), Light/Dark Mode, 5 avatar 3D Apple-style, Lucide SVG, modal preview **`git diff` / isi file**, serta tombol **`+ Room Baru`** yang otomatis membuka sesi Coordinator di Gemini Desktop.
- **Electron `.exe` Frameless macOS**: Bungkus dashboard menjadi aplikasi desktop portable (`Gemini-Swarm-Board.exe`) dengan lampu **Merah / Kuning / Hijau** native dan *drag titlebar*.

---

## 📦 Installation & Setup

### 1. Clone Repositori & Install CLI Harness
```powershell
git clone https://github.com/iqsanazhr/gemini-swarm-board.git
cd gemini-swarm-board
pip install -e .\agent-harness --no-build-isolation --no-deps
```

### 2. Salin Script Swarm & Aset ke `bridge-mcp`
```powershell
$dst = "$env:USERPROFILE\.gemini\config\skills\bridge-mcp\scripts"
New-Item -ItemType Directory -Force -Path "$dst\assets\avatars" | Out-Null
Copy-Item ".\bridge-scripts\*.py" $dst -Force
Copy-Item ".\bridge-scripts\assets\avatars\*.png" "$dst\assets\avatars\" -Force
```

*(Opsional: salin skill ke global Antigravity:)*
```powershell
$sk = "$env:USERPROFILE\.gemini\config\skills\cli-anything-gemini-desktop"
New-Item -ItemType Directory -Force -Path $sk | Out-Null
Copy-Item ".\skills\cli-anything-gemini-desktop\SKILL.md" $sk -Force
```

### 3. Build Aplikasi Desktop `.exe` (Opsional)
```powershell
cd electron-app
npm install
npm run build:exe
```
Hasil build portable berada di `electron-app\dist\Gemini-Swarm-Board.exe`.

---

## 🚀 Usage

1. **Jalankan Gemini Desktop dengan A11y + Anti-Throttling Flags:**
   ```powershell
   .\launch-gemini-a11y.cmd
   ```
   *(Atau klik 2× launcher all-in-one `agy-bridge-launcher.cmd` untuk menyalakan `supergateway` + `ngrok` + cek Gemini Desktop + menu `[D]` Swarm Board UI.)*
2. **Buka Dashboard:**
   - Jalankan `python "$env:USERPROFILE\.gemini\config\skills\bridge-mcp\scripts\swarm_dashboard.py" --open`, **atau**
   - Klik 2× **`electron-app\dist\Gemini-Swarm-Board.exe`**.
3. **Mulai `/swarm` dari 1 Layar:**
   - Klik **`+`** di sebelah **`ROOMS`** → beri judul proyek → klik **`Buat Room`**.
   - Pastikan centang **`Gemini`** aktif → ketik tugasmu → tekan **Enter**.
   - Dashboard otomatis membuka sesi **`Tugas` Coordinator** di Gemini Desktop, yang kemudian men-spawn worker (`writer`, `verifier`, `researcher`, dll.) secara paralel.
4. **Sembunyikan Gemini Desktop (Ghost Mode):**
   Klik tombol **`Sembunyikan`** di toolbar kanan atas Dashboard (atau `python -m cli_anything.gemini_desktop.gemini_desktop_cli ghost on`). Klik **`Buka Jendela Gemini`** kapan saja untuk menampilkan kembali.

### Jalankan Unit Test
```powershell
python -m unittest discover -s ".\agent-harness\cli_anything\gemini_desktop\tests" -p "test_*.py" -v
```

---

## 📁 Structure

```text
gemini-swarm-board/
├── README.md
├── .gitignore
├── launch-gemini-a11y.cmd
├── agy-bridge-launcher.cmd
├── agy-bridge-launcher.ps1
├── agent-harness/
│   ├── setup.py
│   └── cli_anything/gemini_desktop/
│       ├── gemini_desktop_cli.py
│       ├── core/desktop.py
│       ├── utils/{app_locator.py, uia_driver.py, repl_skin.py}
│       └── tests/{test_core.py, test_swarm_board.py, test_swarm_dashboard.py}
├── bridge-scripts/
│   ├── swarm_board.py
│   ├── swarm_dashboard.py
│   ├── swarm_dashboard_ui.py
│   └── assets/avatars/*.png
├── electron-app/
│   ├── package.json
│   ├── main.js
│   ├── preload.js
│   └── build-exe.cmd
└── skills/cli-anything-gemini-desktop/SKILL.md
```
