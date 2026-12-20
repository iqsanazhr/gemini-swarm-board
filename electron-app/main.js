const { app, BrowserWindow, Menu, dialog, ipcMain, session, shell } = require("electron");
const { spawn, spawnSync } = require("child_process");
const fs = require("fs");
const http = require("http");
const os = require("os");
const path = require("path");

const PORT = 8765;
const DASHBOARD_URL = `http://127.0.0.1:${PORT}`;
const OMNI_ADMIN_URL = "http://127.0.0.1:8768";
const OMNI_GATEWAY_URL = process.env.GEMINI_OMNI_GATEWAY_URL || "http://127.0.0.1:8081";
const OMNI_DATA_DIR = path.join(
  process.env.LOCALAPPDATA || path.join(os.homedir(), "AppData", "Local"),
  "GeminiOmni"
);
const DASHBOARD_SCRIPT = path.join(
  os.homedir(),
  ".gemini",
  "config",
  "skills",
  "bridge-mcp",
  "scripts",
  "swarm_dashboard.py"
);
const BRIDGE_MANAGER_SCRIPT = path.join(
  os.homedir(),
  ".gemini",
  "config",
  "skills",
  "bridge-mcp",
  "scripts",
  "bridge_manager.py"
);
const SETTINGS_PATH = path.join(
  os.homedir(),
  ".gemini",
  "antigravity",
  "scratch",
  "gemini-desktop-swarm-settings.json"
);
function resolveOmniExe() {
  const candidates = [
    process.resourcesPath ? path.join(process.resourcesPath, "bin", "gemini-omni.exe") : "",
    path.join(__dirname, "bin", "gemini-omni.exe"),
    path.join(OMNI_DATA_DIR, "gemini-omni.exe"),
  ];
  for (const c of candidates) {
    if (c && fs.existsSync(c)) return c;
  }
  return "";
}

function readSettings() {
  const defaults = {
    auto_ghost: false,
    auto_start_omni: true,
    auto_start_bridge: true,
    gateway_url: OMNI_GATEWAY_URL,
    default_worker_mode: "web2api",
    default_model: "",
    max_steps: 12,
  };
  try {
    if (fs.existsSync(SETTINGS_PATH)) {
      return { ...defaults, ...JSON.parse(fs.readFileSync(SETTINGS_PATH, "utf8")) };
    }
  } catch {}
  return defaults;
}

function isUrlUp(urlStr, timeoutMs = 600) {
  return new Promise((resolve) => {
    const req = http.get(urlStr, { timeout: timeoutMs }, (res) => {
      res.resume();
      resolve(res.statusCode >= 200 && res.statusCode < 500);
    });
    req.on("error", () => resolve(false));
    req.on("timeout", () => {
      req.destroy();
      resolve(false);
    });
  });
}

async function ensureOmniRunning() {
  const s = readSettings();
  if (!s.auto_start_omni) return false;
  const gwUrl = (s.gateway_url || OMNI_GATEWAY_URL).replace(/\/$/, "");
  const adminHealthUrl = `${OMNI_ADMIN_URL}/health`;
  const [gwUp, adminUp] = await Promise.all([isUrlUp(gwUrl, 500), isUrlUp(adminHealthUrl, 500)]);
  if (gwUp && adminUp) return true;

  const omniExe = resolveOmniExe();
  if (!omniExe) return false;

  try {
    fs.mkdirSync(OMNI_DATA_DIR, { recursive: true });
  } catch {}

  const omniArgs = [
    omniExe,
    "serve",
    "--data-dir",
    OMNI_DATA_DIR,
    "--gateway-port",
    "8081",
    "--mcp-port",
    "8767",
    "--admin-port",
    "8768",
  ];

  let spawned = false;
  try {
    // Use pythonw + CREATE_NO_WINDOW (0x08000000) so console-subsystem Rust exe NEVER flashes a terminal window
    const pyCode = [
      "import subprocess,sys",
      "subprocess.Popen(sys.argv[1:],creationflags=0x08000000,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,close_fds=True)",
    ].join(";");
    const p = spawn(PYTHON_GUI, ["-c", pyCode, ...omniArgs], {
      windowsHide: true,
      stdio: "ignore",
    });
    p.unref();
    spawned = true;
  } catch {}

  if (!spawned) {
    try {
      const p = spawn(omniExe, omniArgs.slice(1), {
        windowsHide: true,
        detached: true,
        stdio: "ignore",
      });
      p.unref();
    } catch {
      return false;
    }
  }

  for (let i = 0; i < 20; i++) {
    await new Promise((r) => setTimeout(r, 250));
    const [gOk, aOk] = await Promise.all([isUrlUp(gwUrl, 400), isUrlUp(adminHealthUrl, 400)]);
    if (gOk && aOk) return true;
  }
  return await isUrlUp(adminHealthUrl, 500);
}

async function ensureAgyBridgeRunning() {
  const s = readSettings();
  if (!s.auto_start_bridge) return;
  if (!fs.existsSync(BRIDGE_MANAGER_SCRIPT)) return;
  if (await isUrlUp("http://127.0.0.1:8085/mcp", 500)) return;
  try {
    const p = spawn(PYTHON_GUI, [BRIDGE_MANAGER_SCRIPT, "start", "agy"], {
      windowsHide: true,
      detached: true,
      stdio: "ignore",
    });
    p.unref();
  } catch {}
}

let mainWindow = null;
let ownedServer = null;

function readAdminToken() {
  try {
    const tokenPath = path.join(OMNI_DATA_DIR, "admin-token.txt");
    if (fs.existsSync(tokenPath)) {
      return fs.readFileSync(tokenPath, "utf8").trim();
    }
  } catch {}
  return "";
}

function httpJson(method, urlStr, bodyObj = null, extraHeaders = {}, timeoutMs = 5000) {
  return new Promise((resolve, reject) => {
    const u = new URL(urlStr);
    const payload = bodyObj !== null ? Buffer.from(JSON.stringify(bodyObj), "utf8") : null;
    const headers = { Accept: "application/json", ...extraHeaders };
    if (payload) {
      headers["Content-Type"] = "application/json; charset=utf-8";
      headers["Content-Length"] = String(payload.length);
    }
    const req = http.request(
      {
        hostname: u.hostname,
        port: u.port,
        path: u.pathname + u.search,
        method,
        headers,
        timeout: timeoutMs,
      },
      (res) => {
        const chunks = [];
        res.on("data", (c) => chunks.push(c));
        res.on("end", () => {
          const raw = Buffer.concat(chunks).toString("utf8");
          let data = {};
          try {
            data = raw ? JSON.parse(raw) : {};
          } catch {
            data = { raw };
          }
          resolve({ status: res.statusCode || 0, data });
        });
      }
    );
    req.on("error", reject);
    req.on("timeout", () => {
      req.destroy(new Error("timeout"));
    });
    if (payload) req.write(payload);
    req.end();
  });
}

function isServerUp() {
  return new Promise((resolve) => {
    const req = http.get(DASHBOARD_URL, { timeout: 600 }, (res) => {
      res.resume();
      resolve(res.statusCode >= 200 && res.statusCode < 500);
    });
    req.on("error", () => resolve(false));
    req.on("timeout", () => {
      req.destroy();
      resolve(false);
    });
  });
}

function findPythonW() {
  const candidates = [
    path.join(process.env.LOCALAPPDATA || "", "Microsoft", "WindowsApps", "pythonw.exe"),
    path.join(process.env.LOCALAPPDATA || "", "Programs", "Python", "Python312", "pythonw.exe"),
    path.join(process.env.LOCALAPPDATA || "", "Programs", "Python", "Python311", "pythonw.exe"),
    "C:\\Python312\\pythonw.exe",
  ];
  for (const c of candidates) {
    if (c && fs.existsSync(c)) return c;
  }
  return "pythonw";
}
const PYTHON_GUI = findPythonW();

async function ensureBackendRunning() {
  if (await isServerUp()) return;
  ownedServer = spawn(PYTHON_GUI, [DASHBOARD_SCRIPT, "--port", String(PORT)], {
    windowsHide: true,
    stdio: "ignore",
  });
  for (let i = 0; i < 20; i++) {
    await new Promise((r) => setTimeout(r, 350));
    if (await isServerUp()) return;
  }
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1320,
    height: 840,
    minWidth: 900,
    minHeight: 580,
    frame: false,
    roundedCorners: true,
    backgroundColor: "#ECECEE",
    title: "Gemini Swarm Board",
    icon: path.join(__dirname, "icon.ico"),
    show: false,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      webviewTag: true,
    },
  });

  mainWindow.once("ready-to-show", () => {
    if (mainWindow) mainWindow.show();
  });

  Menu.setApplicationMenu(null);
  mainWindow.webContents.on("before-input-event", (_evt, input) => {
    if (input.type !== "keyDown") return;
    if ((input.control || input.meta) && input.key.toLowerCase() === "r") {
      mainWindow.webContents.reload();
    } else if (input.key === "F12") {
      mainWindow.webContents.toggleDevTools();
    }
  });
  mainWindow.loadURL(DASHBOARD_URL);

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

async function extractAndSyncCookies(loginWin, label, accountId) {
  const token = readAdminToken();
  if (!token) {
    return { ok: false, error: "admin-token.txt tidak ditemukan di %LOCALAPPDATA%\\GeminiOmni" };
  }
  const ses = loginWin.webContents.session;
  // Combine URL-scoped Gemini cookies + .google.com cookies so __Secure-1PSIDTS / SAPISID are never missed
  const [urlCookies, domCookies] = await Promise.all([
    ses.cookies.get({ url: "https://gemini.google.com/app" }),
    ses.cookies.get({ domain: "google.com" }),
  ]);
  const cookieMap = new Map();
  for (const c of [...domCookies, ...urlCookies]) {
    if (c.name && c.value) cookieMap.set(c.name, c.value);
  }
  const cookieList = Array.from(cookieMap.entries());
  const cookieStr = cookieList.map(([k, v]) => `${k}=${v}`).join("; ");
  const sapisid =
    cookieMap.get("SAPISID") ||
    cookieMap.get("__Secure-3PAPISID") ||
    cookieMap.get("__Secure-1PAPISID") ||
    null;
  const hasPsid = cookieMap.has("__Secure-1PSID") || cookieMap.has("__Secure-3PSID");
  const hasPsidTs = cookieMap.has("__Secure-1PSIDTS") || cookieMap.has("__Secure-3PSIDTS");

  if (!hasPsid || !sapisid) {
    return { ok: false, error: "Belum login lengkap ke Google (menunggu __Secure-1PSID & SAPISID)." };
  }

  let xsrfToken = null;
  let geminiBl = null;
  try {
    const pageMeta = await loginWin.webContents.executeJavaScript(`
      (() => {
        const wiz = window.WIZ_global_data || {};
        const html = document.documentElement ? document.documentElement.innerHTML : "";
        const pick = (k) => {
          const m = html.match(new RegExp('"' + k + '":"([^"]+)"'));
          return m ? m[1] : null;
        };
        return {
          xsrfToken: wiz.SNlM0e || pick("SNlM0e"),
          geminiBl: wiz.cfb2h || pick("cfb2h")
        };
      })()
    `);
    xsrfToken = pageMeta?.xsrfToken || null;
    geminiBl = pageMeta?.geminiBl || null;
  } catch {}

  const body = {
    cookie: cookieStr,
    sapisid,
    xsrf_token: xsrfToken,
    gemini_bl: geminiBl,
    mode: accountId ? "upsert" : "add",
  };
  if (accountId) body.account_id = accountId;
  if (label && !accountId) body.label = label;

  const resp = await httpJson(
    "POST",
    `${OMNI_ADMIN_URL}/api/gateway/cookies`,
    body,
    { "X-Admin-Token": token },
    8000
  );
  if (resp.status >= 200 && resp.status < 300) {
    return {
      ok: true,
      result: resp.data,
      cookieCount: cookieList.length,
      hasXsrf: Boolean(xsrfToken),
      hasPsidTs,
    };
  }
  return { ok: false, status: resp.status, error: resp.data?.error || JSON.stringify(resp.data) };
}

function openGoogleLoginWindow({ label = "", accountId = "" } = {}) {
  return new Promise((resolve) => {
    const slot = accountId || `slot-${Date.now()}`;
    const ses = session.fromPartition(`persist:gemini-omni-${slot}`);
    const loginWin = new BrowserWindow({
      width: 520,
      height: 700,
      parent: mainWindow || undefined,
      modal: false,
      title: `Login Akun Google${label ? " — " + label : ""} (Auto-Sync Web2API)`,
      icon: path.join(__dirname, "icon.ico"),
      autoHideMenuBar: true,
      webPreferences: {
        session: ses,
        contextIsolation: true,
        nodeIntegration: false,
      },
    });

    let settled = false;
    let pollTimer = null;
    const finish = (res) => {
      if (settled) return;
      settled = true;
      if (pollTimer) clearInterval(pollTimer);
      resolve(res);
    };

    loginWin.loadURL("https://gemini.google.com/app");

    // Auto-sync once user lands on gemini.google.com/app with valid session cookies & SNlM0e
    pollTimer = setInterval(async () => {
      if (loginWin.isDestroyed()) return;
      try {
        const curUrl = loginWin.webContents.getURL();
        if (!curUrl.startsWith("https://gemini.google.com/")) return;
        const cookies = await ses.cookies.get({ domain: "google.com" });
        const names = new Set(cookies.map((c) => c.name));
        if (!names.has("__Secure-1PSID") && !names.has("__Secure-3PSID")) return;
        const res = await extractAndSyncCookies(loginWin, label, accountId);
        if (res.ok && res.hasXsrf) {
          finish(res);
          setTimeout(() => {
            if (!loginWin.isDestroyed()) loginWin.close();
          }, 600);
        }
      } catch {}
    }, 2500);

    loginWin.on("close", async () => {
      if (!settled) {
        try {
          const res = await extractAndSyncCookies(loginWin, label, accountId);
          finish(res);
        } catch (err) {
          finish({ ok: false, error: String(err) });
        }
      }
    });
  });
}

ipcMain.handle("win:close", () => {
  if (mainWindow) mainWindow.close();
});
ipcMain.handle("win:minimize", () => {
  if (mainWindow) mainWindow.minimize();
});
ipcMain.handle("win:toggle-maximize", () => {
  if (!mainWindow) return;
  if (mainWindow.isMaximized()) mainWindow.unmaximize();
  else mainWindow.maximize();
});
ipcMain.handle("dialog:pick-folder", async () => {
  if (!mainWindow) return { canceled: true, path: "" };
  const res = await dialog.showOpenDialog(mainWindow, {
    title: "Pilih Folder Workspace Proyek",
    properties: ["openDirectory"],
  });
  if (res.canceled || !res.filePaths || !res.filePaths.length) {
    return { canceled: true, path: "" };
  }
  return { canceled: false, path: res.filePaths[0] };
});

ipcMain.handle("omni:login-google", async () => {
  await shell.openExternal("https://gemini.google.com/app");
  return {
    ok: true,
    opened_external: true,
    extension_dir: path.join(OMNI_DATA_DIR, "extension"),
  };
});
ipcMain.handle("omni:gateway-status", async () => {
  try {
    const resp = await httpJson("GET", `${OMNI_GATEWAY_URL}/`, null, {}, 3000);
    return { ok: resp.status >= 200 && resp.status < 300, online: resp.status >= 200 && resp.status < 300, ...resp.data };
  } catch (err) {
    return { ok: false, online: false, error: String(err) };
  }
});
ipcMain.handle("omni:list-accounts", async () => {
  const token = readAdminToken();
  if (!token) return { ok: false, error: "admin-token.txt missing", accounts: [] };
  try {
    const resp = await httpJson("GET", `${OMNI_ADMIN_URL}/api/accounts`, null, { "X-Admin-Token": token }, 4000);
    if (resp.status >= 200 && resp.status < 300) {
      return { ok: true, accounts: resp.data.accounts || resp.data || [] };
    }
    return { ok: false, status: resp.status, error: resp.data?.error || "failed", accounts: [] };
  } catch (err) {
    return { ok: false, error: String(err), accounts: [] };
  }
});
ipcMain.handle("omni:patch-account", async (_evt, { id, patch }) => {
  const token = readAdminToken();
  if (!token) return { ok: false, error: "admin-token.txt missing" };
  try {
    const resp = await httpJson(
      "PATCH",
      `${OMNI_ADMIN_URL}/api/accounts/${encodeURIComponent(id)}`,
      patch,
      { "X-Admin-Token": token },
      4000
    );
    return { ok: resp.status >= 200 && resp.status < 300, status: resp.status, data: resp.data };
  } catch (err) {
    return { ok: false, error: String(err) };
  }
});
ipcMain.handle("omni:delete-account", async (_evt, { id }) => {
  const token = readAdminToken();
  if (!token) return { ok: false, error: "admin-token.txt missing" };
  try {
    const resp = await httpJson(
      "DELETE",
      `${OMNI_ADMIN_URL}/api/accounts/${encodeURIComponent(id)}`,
      null,
      { "X-Admin-Token": token },
      4000
    );
    return { ok: resp.status >= 200 && resp.status < 300, status: resp.status, data: resp.data };
  } catch (err) {
    return { ok: false, error: String(err) };
  }
});
ipcMain.handle("omni:open-admin", () => {
  shell.openExternal(OMNI_ADMIN_URL);
  return { ok: true };
});

app.whenReady().then(async () => {
  // Start Swarm Board backend + bundled Gemini Omni daemon in parallel (100% Web2API, zero Win UI)
  await Promise.all([ensureBackendRunning(), ensureOmniRunning()]);
  createWindow();
  ensureAgyBridgeRunning();
});

app.on("window-all-closed", () => {
  if (ownedServer) {
    try {
      ownedServer.kill();
    } catch {}
    ownedServer = null;
  }
  app.quit();
});
