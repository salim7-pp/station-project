const { app, BrowserWindow } = require('electron');
const fs = require('fs'), path = require('path');
const SERVER = 'https://station.pythonanywhere.com';

app.whenReady().then(() => {
  const w = new BrowserWindow({ width: 1200, height: 800, icon: __dirname + '/station_icon.ico', autoHideMenuBar: true, title: 'Station merimeche' });
  w.loadFile('index.html');
  // نسخ احتياطي يومي إلى المستندات (يعمل عندما يكون المدير مسجلا الدخول)
  async function backup() {
    try {
      const tok = await w.webContents.executeJavaScript("localStorage.getItem('fs_tok')");
      if (!tok) return;
      const dir = path.join(app.getPath('documents'), 'Station merimeche backups');
      const d = new Date(), day = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
      const file = path.join(dir, 'backup-' + day + '.db');
      if (fs.existsSync(file)) return;
      const r = await fetch(SERVER + '/api/backup', { headers: { Authorization: 'Bearer ' + tok } });
      if (!r.ok) return;
      fs.mkdirSync(dir, { recursive: true });
      fs.writeFileSync(file, Buffer.from(await r.arrayBuffer()));
      fs.readdirSync(dir).filter(f => /^backup-.*\.db$/.test(f)).sort().slice(0, -30).forEach(f => fs.unlinkSync(path.join(dir, f)));
    } catch (e) {}
  }
  w.webContents.on('did-finish-load', () => setTimeout(backup, 20000));
  setInterval(backup, 60 * 60 * 1000);
});
app.on('window-all-closed', () => app.quit());
