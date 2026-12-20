<div align="center">
  <img src="./docs/icon.svg" alt="Gemini Swarm Board Icon" width="112" />
  <h1>Gemini Swarm Board Harness</h1>
  <p>
    <strong>Harness multi-agent <code>/swarm</code> hybrid (Headless Web2API <code>gemini-omni</code> + Google Gemini Desktop mode <code>Tugas</code>) — dilengkapi bundled <code>bridge-mcp-agy</code>, Login Google tanpa ekstensi, Pengaturan split-pane macOS, rate-limiting guardrails, transkrip chat AI, dan Electron <code>.exe</code> bebas kedipan terminal.</strong>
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

- **Bundled All-in-One (`Swarm Board` + `gemini-omni` Web2API + `bridge-mcp-agy`)**: Buka `Gemini-Swarm-Board.exe` sekali — otomatis menyalakan Swarm Board (`:8765`), Gateway Web2API (`:8081`), dan `AGY Omni MCP Bridge` (`:8085`) secara senyap menggunakan **`pythonw.exe`** (0 kedipan terminal Windows).
- **Headless Web2API Worker (`web2api_worker.py`)**: Spawn & follow-up worker paralel murni lewat HTTP (`/v1/chat/completions` & `/v1/agent/run`) tanpa UI scan atau clipboard hijack, lengkap dengan sesi persisten (`sessions/<name>.json`), tool-calling loop lokal, dan **Live Worker Chat Transcript Viewer** (klik kartu worker di `MEMBERS`).
- **Rate-Limiting Guardrails**: Jeda antar step (`step_delay_sec`, default `2s`), batas worker paralel (`max_concurrent_workers`, default `2`), dan stop aman saat HTTP `429` tanpa retry agresif.
- **Unified macOS Settings Split-Pane (Light & Dark)**: Satu pintu bergaya macOS/Spacedive untuk **Akun & Kuota** (Login Google bawaan Electron tanpa ekstensi browser, soft limit per jam/hari, progress bar usage, aktifkan/hapus akun), **Layanan & Bridge** (Start/Stop + Salin `/mcp` + Apple pill switches auto-start), dan **Worker & Limit** (segmented control mode worker).
- **Optimistic Composer UI**: Teks input langsung bersih seketika saat dikirim dengan spinner loading `650ms` (otomatis mengembalikan draft jika gagal).
- **Mode Hybrid UIA Fallback (`cli-anything-gemini-desktop`)**: Tetap mendukung kontrol semantik Gemini Desktop (`--force-renderer-accessibility`, `TogglePattern`, **Ghost Mode**).
- **Shared Swarm Board (`swarm_board.py`)**: Papan pesan append-only (`board.jsonl`), `#seq`, `@mention`, tag `[done]` / `[blocker]`, exclusive lock Windows (`msvcrt.locking`), live task checklist (`agy_swarm_task`), auto-capture `chat_title` + `agy_swarm_followup`, archive/delete room, dan isolasi **`git worktree`**.
- **Electron `.exe` Frameless macOS (`Liquid Light` Icon)**: Icon multi-size squircle `16–256px` bergaya Gemini Liquid Glass dengan lampu **Merah / Kuning / Hijau** native.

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

1. **Buka Aplikasi Desktop All-in-One:**
   - Klik 2× **`electron-app\dist\Gemini-Swarm-Board.exe`** (berjalan senyap via `pythonw.exe` tanpa kedipan terminal).
   - Otomatis menyalakan **Swarm Board** (`:8765`), **`gemini-omni` Web2API Gateway** (`:8081`), dan **AGY Omni MCP Bridge / `bridge-mcp-agy`** (`:8085`) sesuai pengaturan auto-start.
   - *(Opsional browser saja: `python "$env:USERPROFILE\.gemini\config\skills\bridge-mcp\scripts\swarm_dashboard.py" --open`.)*
2. **Atur Akun, Layanan & Limit di `Pengaturan` (`⚙`):**
   - **Akun & Kuota:** klik **`+ Login Google`** untuk sinkronisasi akun langsung di jendela Electron (tanpa ekstensi browser), lalu atur **soft limit per jam & per hari** tiap akun.
   - **Layanan & Bridge:** Start/Stop `gemini-omni` & `AGY Omni MCP Bridge`, salin URL `/mcp`, dan atur toggle **Auto-Start** / **Auto Ghost Mode**.
   - **Worker & Limit:** pilih default mode, `Gateway URL`, `Default Model`, `Max Steps`, **`Jeda antar Step (detik)`**, dan **`Maks Worker Web2API Paralel`**.
3. **Mulai `/swarm` dari 1 Layar:**
   - Klik **`+`** di sebelah **`ROOMS`** → beri judul proyek → klik **`Buat Room`**.
   - Pilih mode 1-klik langsung di composer:
     - **`Web2API`** — eksekusi headless CLI/HTTP paralel (`0` UI scan, klik kartu worker di `MEMBERS` untuk membuka **Transkrip Chat AI** lengkap).
     - **`Win UI`** — fallback Google Gemini Desktop Windows UIA (`--force-renderer-accessibility` + Ghost Mode).
   - Ketik tugasmu → tekan **Enter** (input langsung kosong dengan spinner loading).
4. **Ghost Mode (khusus mode `Win UI`):**
   Klik ikon mata (**Sembunyikan Gemini Desktop**) di toolbar kanan atas, atau ikon jendela untuk menampilkannya kembali.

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
│       └── tests/{test_core.py, test_swarm_board.py, test_swarm_dashboard.py, test_web2api_worker.py}
├── bridge-scripts/
│   ├── swarm_board.py
│   ├── swarm_dashboard.py
│   ├── swarm_dashboard_ui.py
│   ├── web2api_worker.py
│   └── assets/avatars/*.png
├── docs/
│   ├── icon.png
│   ├── preview.png
│   └── characters.png
├── electron-app/
│   ├── icon.ico
│   ├── package.json
│   ├── main.js
│   ├── preload.js
│   └── build-exe.cmd
└── skills/cli-anything-gemini-desktop/SKILL.md
```
