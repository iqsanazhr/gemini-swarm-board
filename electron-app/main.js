const { app, BrowserWindow, ipcMain } = require("electron");
const { spawn, spawnSync } = require("child_process");
const http = require("http");
const os = require("os");
const path = require("path");

const PORT = 8765;
const DASHBOARD_URL = `http://127.0.0.1:${PORT}`;
const DASHBOARD_SCRIPT = path.join(
  os.homedir(),
  ".gemini",
  "config",
  "skills",
  "bridge-mcp",
  "scripts",
  "swarm_dashboard.py"
);

let mainWindow = null;
let ownedServer = null;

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

async function ensureBackendRunning() {
  if (await isServerUp()) return;
  ownedServer = spawn("python", [DASHBOARD_SCRIPT, "--port", String(PORT)], {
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
    },
  });

  mainWindow.once("ready-to-show", () => {
    if (mainWindow) mainWindow.show();
  });

  mainWindow.loadURL(DASHBOARD_URL);

  mainWindow.on("closed", () => {
    mainWindow = null;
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

function setGeminiGhost(state) {
  try {
    const args = ["-m", "cli_anything.gemini_desktop.gemini_desktop_cli", "ghost", state];
    if (state === "off") {
      spawnSync("python", args, { windowsHide: true, timeout: 3000, stdio: "ignore" });
    } else {
      spawn("python", args, { windowsHide: true, stdio: "ignore" });
    }
  } catch {}
}

app.whenReady().then(async () => {
  await ensureBackendRunning();
  setGeminiGhost("on");
  createWindow();
});

app.on("window-all-closed", () => {
  setGeminiGhost("off");
  if (ownedServer) {
    try {
      ownedServer.kill();
    } catch {}
    ownedServer = null;
  }
  app.quit();
});
