const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("swarmWindow", {
  isElectron: true,
  close: () => ipcRenderer.invoke("win:close"),
  minimize: () => ipcRenderer.invoke("win:minimize"),
  toggleMaximize: () => ipcRenderer.invoke("win:toggle-maximize"),
});
