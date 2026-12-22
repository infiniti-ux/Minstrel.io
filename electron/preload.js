const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('minstrel', {
  toggleFullscreen: () => ipcRenderer.invoke('window:toggle-fullscreen'),
  resizeWindow: (width, height) => ipcRenderer.invoke('window:resize', width, height),
  getScreenSize: () => ipcRenderer.invoke('window:screen-size'),
});
