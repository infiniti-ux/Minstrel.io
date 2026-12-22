const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');

let mainWindow = null;

function createWindow() {
  const display = require('electron').screen.getPrimaryDisplay();
  const width = Math.min(1920, display.size.width);
  const height = Math.min(1080, display.size.height);
  mainWindow = new BrowserWindow({
    width,
    height,
    minWidth: 1100,
    minHeight: 700,
    backgroundColor: '#f4f1e8',
    title: 'Minstrel.io - Jeopardy Workspace',
    icon: path.join(__dirname, '..', 'assets', 'icon.png'),
    autoHideMenuBar: true,
    show: false,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      preload: path.join(__dirname, 'preload.js'),
    },
  });
  mainWindow.setMenuBarVisibility(false);
  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    mainWindow.focus();
  });
  mainWindow.webContents.on('did-fail-load', (_event, code, description) => {
    console.error(`Failed to load Minstrel.io: ${code} ${description}`);
  });
  mainWindow.loadFile(path.join(__dirname, '..', 'web', 'index.html'));
  mainWindow.on('closed', () => { mainWindow = null; });
}

app.whenReady().then(() => {
  createWindow();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

ipcMain.handle('window:toggle-fullscreen', () => {
  const window = BrowserWindow.getFocusedWindow() || mainWindow;
  if (!window) return false;
  window.setFullScreen(!window.isFullScreen());
  return window.isFullScreen();
});

ipcMain.handle('window:resize', (_event, width, height) => {
  if (!mainWindow) return null;
  const w = Math.max(1100, Math.min(3840, Number(width) || 1920));
  const h = Math.max(700, Math.min(2160, Number(height) || 1080));
  mainWindow.setSize(w, h);
  return { width: w, height: h };
});

ipcMain.handle('window:screen-size', () => {
  const display = require('electron').screen.getPrimaryDisplay();
  return { width: display.size.width, height: display.size.height, scale: display.scaleFactor };
});
