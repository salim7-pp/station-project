const { app, BrowserWindow } = require('electron');
app.whenReady().then(() => {
  const w = new BrowserWindow({ width: 1200, height: 800, icon: __dirname + '/station_icon.ico', autoHideMenuBar: true, title: 'Station merimeche' });
  w.loadFile('index.html');
});
app.on('window-all-closed', () => app.quit());
