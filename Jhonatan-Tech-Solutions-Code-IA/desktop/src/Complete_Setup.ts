// CHECKPOINT 4 - PARTE 2: Desktop App (Electron)

// desktop/package.json
{
  "name": "jhonatan-tech-desktop",
  "version": "1.0.0",
  "description": "Jhonatan Tech Solutions Code IA - Desktop App",
  "main": "dist/main.js",
  "homepage": "./",
  "scripts": {
    "react-start": "react-scripts start",
    "react-build": "react-scripts build",
    "electron-start": "wait-on http://localhost:3000 && electron .",
    "start": "concurrently \"npm run react-start\" \"wait-on http://localhost:3000 && electron .\"",
    "build": "npm run react-build && electron-builder",
    "dist": "npm run react-build && electron-builder -mwl",
    "pack": "electron-builder --dir",
    "postinstall": "install-app-deps",
    "publish": "electron-builder -p always"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-scripts": "5.0.1",
    "axios": "^1.3.0",
    "@monaco-editor/react": "^4.4.5",
    "electron-squirrel-startup": "^1.1.0"
  },
  "devDependencies": {
    "@types/react": "^18.0.0",
    "@types/react-dom": "^18.0.0",
    "@types/node": "^18.0.0",
    "electron": "^latest",
    "electron-builder": "^24.4.0",
    "electron-is-dev": "^2.0.0",
    "electron-log": "^4.4.8",
    "electron-updater": "^5.3.0",
    "wait-on": "^6.0.1",
    "concurrently": "^7.0.0",
    "typescript": "^4.9.5"
  },
  "build": {
    "appId": "com.jhonatan.tech",
    "productName": "Jhonatan Tech",
    "files": [
      "dist/",
      "node_modules/",
      "package.json"
    ],
    "win": {
      "target": [
        {
          "target": "nsis",
          "arch": [
            "x64"
          ]
        },
        {
          "target": "portable",
          "arch": [
            "x64"
          ]
        }
      ]
    },
    "mac": {
      "target": [
        "dmg",
        "zip"
      ]
    },
    "linux": {
      "target": [
        "AppImage",
        "deb"
      ]
    }
  }
}

// desktop/public/electron.js
const { app, BrowserWindow, Menu, ipcMain, autoUpdater } = require('electron');
const path = require('path');
const isDev = require('electron-is-dev');
const log = require('electron-log');

let mainWindow;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 900,
    minHeight: 700,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true,
      enableRemoteModule: false,
    },
  });

  const startUrl = isDev
    ? 'http://localhost:3000'
    : `file://${path.join(__dirname, '../build/index.html')}`;

  mainWindow.loadURL(startUrl);

  if (isDev) {
    mainWindow.webContents.openDevTools();
  }

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

app.on('ready', () => {
  createWindow();
  setupAutoUpdater();
  createMenu();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (mainWindow === null) {
    createWindow();
  }
});

function createMenu() {
  const template = [
    {
      label: 'File',
      submenu: [
        { label: 'Exit', accelerator: 'CmdOrCtrl+Q', click: () => app.quit() },
      ],
    },
    {
      label: 'Edit',
      submenu: [
        { label: 'Undo', accelerator: 'CmdOrCtrl+Z', role: 'undo' },
        { label: 'Redo', accelerator: 'CmdOrCtrl+Y', role: 'redo' },
        { type: 'separator' },
        { label: 'Cut', accelerator: 'CmdOrCtrl+X', role: 'cut' },
        { label: 'Copy', accelerator: 'CmdOrCtrl+C', role: 'copy' },
        { label: 'Paste', accelerator: 'CmdOrCtrl+V', role: 'paste' },
      ],
    },
    {
      label: 'View',
      submenu: [
        { role: 'reload' },
        { role: 'toggleDevTools' },
        { type: 'separator' },
        { role: 'resetZoom' },
        { role: 'zoomIn' },
        { role: 'zoomOut' },
      ],
    },
    {
      label: 'Help',
      submenu: [
        {
          label: 'About',
          click: () => {
            log.info('About Jhonatan Tech');
          },
        },
      ],
    },
  ];

  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

function setupAutoUpdater() {
  const server = 'https://your-release-server.com';
  const url = `${server}/update/${process.platform}/${app.getVersion()}`;

  autoUpdater.setFeedURL(url);
  autoUpdater.checkForUpdatesAndNotify();

  // Check for updates periodically
  setInterval(() => {
    autoUpdater.checkForUpdates();
  }, 3600000); // Check every hour
}

// IPC Handlers
ipcMain.handle('get-version', () => app.getVersion());
ipcMain.handle('get-path', (event, name) => app.getPath(name));
ipcMain.handle('restart-app', () => {
  autoUpdater.quitAndInstall();
});

// Auto-updater events
autoUpdater.on('update-downloaded', () => {
  mainWindow.webContents.send('update-available');
});

// desktop/public/preload.js
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electron', {
  ipcRenderer: {
    invoke: ipcRenderer.invoke,
    on: ipcRenderer.on,
    once: ipcRenderer.once,
    send: ipcRenderer.send,
  },
});

// desktop/src/App.tsx
import React, { useEffect, useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Box, AppBar, Toolbar, Typography, Container } from '@mui/material';
import LoginPage from './pages/LoginPage';
import EditorPage from './pages/EditorPage';
import ProjectsPage from './pages/ProjectsPage';
import UpdatePrompt from './components/UpdatePrompt';

const DesktopApp: React.FC = () => {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [updateAvailable, setUpdateAvailable] = useState(false);

  useEffect(() => {
    // Check login status
    const token = localStorage.getItem('token');
    setIsLoggedIn(!!token);

    // Listen for update notifications
    if (window.electron) {
      window.electron.ipcRenderer.on('update-available', () => {
        setUpdateAvailable(true);
      });
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsLoggedIn(false);
  };

  return (
    <Router>
      {updateAvailable && <UpdatePrompt />}
      
      {isLoggedIn ? (
        <Box sx={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
          <AppBar position="static" color="default">
            <Toolbar>
              <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 'bold' }}>
                Jhonatan Tech Solutions
              </Typography>
              <Typography
                sx={{ cursor: 'pointer', color: '#3498db' }}
                onClick={handleLogout}
              >
                Logout
              </Typography>
            </Toolbar>
          </AppBar>
          
          <Container maxWidth="lg" sx={{ flexGrow: 1, py: 2 }}>
            <Routes>
              <Route path="/" element={<EditorPage />} />
              <Route path="/projects" element={<ProjectsPage />} />
              <Route path="*" element={<Navigate to="/" />} />
            </Routes>
          </Container>
        </Box>
      ) : (
        <Routes>
          <Route
            path="/"
            element={<LoginPage onLoginSuccess={() => setIsLoggedIn(true)} />}
          />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      )}
    </Router>
  );
};

export default DesktopApp;

// desktop/src/components/UpdatePrompt.tsx
import React from 'react';
import { Dialog, DialogTitle, DialogContent, DialogActions, Button } from '@mui/material';

const UpdatePrompt: React.FC = () => {
  const [open, setOpen] = React.useState(true);

  const handleUpdate = () => {
    if (window.electron) {
      window.electron.ipcRenderer.invoke('restart-app');
    }
  };

  const handleLater = () => {
    setOpen(false);
  };

  return (
    <Dialog open={open}>
      <DialogTitle>Update Available</DialogTitle>
      <DialogContent>
        A new version of Jhonatan Tech is available. Would you like to update now?
      </DialogContent>
      <DialogActions>
        <Button onClick={handleLater}>Later</Button>
        <Button onClick={handleUpdate} variant="contained" color="primary">
          Update Now
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default UpdatePrompt;

// desktop/src/main.tsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css';

// Declare electron global
declare global {
  interface Window {
    electron: any;
  }
}

const root = ReactDOM.createRoot(document.getElementById('root') as HTMLElement);
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
