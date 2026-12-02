/* GUI-Rauchtest: Startseite, APIC-Login, Labs & Stände, Benutzerverwaltung, Benutzerwechsel.
   Aufruf: node tests/gui/smoke.js      (braucht Node.js und Playwright mit Chromium)
   Startet Datacenter Prep selbst auf einem freien Port mit leerem Datenordner. */
'use strict';
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const net = require('net');

let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { console.log('Playwright nicht installiert – GUI-Test übersprungen.'); process.exit(0); }

const ROOT = path.resolve(__dirname, '..', '..');
const freePort = () => new Promise(res => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
const fails = [];
const check = (ok, msg) => { console.log((ok ? '  ok   ' : '  FEHLER ') + msg); if (!ok) fails.push(msg); };

(async () => {
  const port = await freePort();
  const data = fs.mkdtempSync(path.join(os.tmpdir(), 'dcprep-gui-'));
  const srv = spawn(process.env.PYTHON || 'python3', ['start.py', '--port', String(port), '--no-browser', '--data', data, '--discovery', '0.05'], { cwd: ROOT, stdio: 'ignore' });
  const U = 'http://127.0.0.1:' + port + '/';
  for (let i = 0; i < 50; i++) { try { await fetch(U + 'dp/me'); break; } catch (e) { await new Promise(r => setTimeout(r, 200)); } }
  const b = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
  const errs = [];
  try {
    const p = await (await b.newContext({ viewport: { width: 1400, height: 900 } })).newPage();
    p.on('pageerror', e => errs.push(e.message));
    p.on('dialog', d => d.accept());
    const L = id => p.locator('.labrow').filter({ has: p.locator('.labrow-t > b', { hasText: new RegExp('^' + id + ' ') }) }).first();
    const confirm = async () => { await p.click('.modal .btn.primary'); await p.waitForTimeout(1200); };

    await p.goto(U); await p.waitForSelector('.ucards');
    check(await p.locator('.ucard:has-text("standard")').count() === 1, 'Startseite zeigt Benutzer standard');
    await p.click('.ucard:has-text("standard")'); await p.waitForSelector('.login-who');
    check((await p.textContent('.login-who')).includes('standard'), 'APIC-Login zeigt die Übungswelt');
    await p.fill('input[type=password]', 'admin'); await p.click('text=Login'); await p.waitForSelector('.tabs');

    await p.evaluate(() => App.go('sim', 'labs')); await p.waitForSelector('.lablist');
    check(await p.locator('.lablist header').count() === 6, 'Sechs Abschnitte im Lernpfad');
    const ids = await p.locator('.labrow-t > b').allTextContents();
    const numbers = ids.filter(t => /^\d{2} /.test(t)).map(t => Number(t.slice(0, 2)));
    check(numbers.length === 51 && new Set(numbers).size === 51, 'Alle 51 Labs genau einmal sichtbar');
    check(numbers.indexOf(32) < numbers.indexOf(4) && numbers.indexOf(49) < numbers.indexOf(50), 'Vorübungen vor Transferfällen');
    await L('03').locator('.labrow-act button:has-text("Starten")').click(); await confirm();
    check(await p.evaluate(() => App.state.lab && App.state.lab.id) === '03-tenant-epg', 'Lab 03 gestartet');
    await p.click('.card.lab button:has-text("Lab prüfen")'); await p.waitForSelector('.trace-sum');
    check(/von 9 Prüfungen/.test(await p.textContent('.trace-sum')), 'Lab-Prüfung läuft');
    // B-09: Farbschema und Tastatur
    const theme = p.locator('button.tbtn[aria-label="Farbschema"]');
    await theme.click(); await theme.click();
    check(await p.evaluate(() => document.documentElement.getAttribute('data-theme')) === 'dark', 'Farbschema auf Dunkel umschaltbar');
    await theme.click();
    check(await p.evaluate(() => !document.documentElement.hasAttribute('data-theme')), 'Farbschema zurück auf Auto');
    check(await p.evaluate(() => document.querySelector('.tabs .tab').getAttribute('tabindex')) === '0', 'Haupt-Tabs sind per Tastatur erreichbar');
    await p.keyboard.press('Alt+3'); await p.waitForTimeout(300);
    check(await p.evaluate(() => App.tab) === 'fabric', 'Alt+3 wechselt zu Fabric');
    await p.evaluate(() => App.go('sim', 'simset')); await p.waitForSelector('text=Simulierte Uhr');
    await p.click('button:has-text("+1 min")'); await p.waitForTimeout(400);
    check(/Versatz 60 s/.test(await p.textContent('.card:has-text("Simulierte Uhr")')), 'Simulierte Uhr: +1 min vorgespult');
    await p.evaluate(() => App.go('sim', 'labs')); await p.waitForSelector('.card.lab');
    await p.click('.card.lab button:has-text("Stand speichern")'); await p.waitForSelector('.modal');
    await p.fill('.modal input', 'mein-stand'); await confirm();
    await p.evaluate(() => App.go('sim', 'labs')); await p.waitForTimeout(600);
    await L('04').locator('.labrow-act button:has-text("Starten")').click(); await confirm();
    await L('03').locator('.labrow-act button:has-text("Stände (")').click();
    const t3 = await L('03').textContent();
    check(t3.includes('auto-03-tenant-epg') && t3.includes('mein-stand'), 'Lab 03 hat automatischen und eigenen Stand');
    await L('03').locator('.labrow-act button:has-text("Fortsetzen")').click(); await confirm();
    check(await p.evaluate(() => App.state.lab && App.state.lab.id) === '03-tenant-epg', 'Fortsetzen lädt Lab 03');
    await p.locator('.card.lab button:has-text("Auf Default")').click(); await p.waitForSelector('.modal');
    await p.check('.modal input[type=checkbox]'); await confirm();
    check((await L('03').textContent()).includes('Stände (0)'), 'Default mit Löschen entfernt alle Stände');

    // Dieselben sichtbaren Befunde müssen im geführten Lab wie bei der automatischen Abnahme entstehen.
    const flow = async (src, dst, proto, port) => {
      await p.evaluate(() => App.go('ops', 'vis'));
      const panel = p.locator('.traffic');
      await panel.locator('select').nth(0).selectOption(src);
      await panel.locator('select').nth(1).selectOption(dst);
      await panel.locator('select').nth(2).selectOption(proto);
      await panel.locator('input[placeholder=Port]').fill(String(port));
      await panel.getByRole('button', { name: 'Start' }).click();
      return (await p.locator('.trace .verdict').innerText()).trim();
    };
    for (const id of ['49', '50']) {
      await p.evaluate(() => App.go('sim', 'labs'));
      await L(id).locator('.labrow-act button:has-text("Starten")').click(); await confirm();
      await p.evaluate(() => App.go('sim', 'vcenter'));
      const groups = p.getByRole('heading', { name: /Distributed Port Groups/ }).locator('xpath=following-sibling::*[1]');
      const names = await groups.innerText();
      check(names.includes('Shop|Webshop|Web') && names.includes('Shop|Webshop|App') === (id === '50'), 'Lab ' + id + ': sichtbare Port Groups');
      check((await flow('web1', 'app1', 'tcp', 8080)).includes(id === '49' ? 'ALLOW' : 'DROP'), 'Lab ' + id + ': physischer Vergleichspfad');
      check((await flow('web-vm1', 'app-vm1', 'tcp', 8080)).includes('DROP'), 'Lab ' + id + ': virtueller Dienst fällt aus');
      if (id === '49') {
        await p.evaluate(() => API.postMo('uni/tn-Shop/ap-Webshop/epg-App', {
          fvAEPg: { attributes: {}, children: [{ fvRsDomAtt: { attributes: { tDn: 'uni/vmmp-VMware/dom-VDS-Prod', resImedcy: 'immediate' } } }] },
        }));
      } else {
        check((await flow('web-vm1', 'app-vm1', 'icmp', 0)).includes('ALLOW'), 'Lab 50: virtueller Ping gelingt');
        check((await flow('web1', 'app1', 'tcp', 8081)).includes('ALLOW'), 'Lab 50: falscher Port vor Änderung offen');
        const limits = await p.evaluate(async () => {
          const dn = 'uni/tn-Shop/flt-tcp-8080/e-tcp-8080';
          const limits = async () => (await API.mo(dn)).map(r => [r.vzEntry.attributes.dFromPort, r.vzEntry.attributes.dToPort]);
          const observations = [await limits()];
          for (let n = 0; n < 2; n++) {
            await API.postMo(dn, { vzEntry: { attributes: { dFromPort: '8080', dToPort: '8080' } } });
            observations.push(await limits());
          }
          return observations;
        });
        check(JSON.stringify(limits) === JSON.stringify([[['8081', '8081']], [['8080', '8080']], [['8080', '8080']]]), 'Lab 50: GET vor und nach zwei identischen POSTs');
        check((await flow('web1', 'app1', 'tcp', 8081)).includes('DROP'), 'Lab 50: alter Port wieder geschlossen');
      }
      check((await flow('web-vm1', 'app-vm1', 'tcp', 8080)).includes('ALLOW'), 'Lab ' + id + ': virtueller Dienst repariert');
      check((await flow('web-vm1', 'app-vm1', 'tcp', 22)).includes('DROP'), 'Lab ' + id + ': SSH weiterhin gesperrt');
    }

    await p.click('.tbtn:has-text("👤")'); await p.click('.ctxitem:has-text("Benutzerverwaltung")'); await p.waitForSelector('.modal table');
    await p.locator('.modal .card input').first().fill('Anna');
    await p.locator('.modal .card input[type=password]').first().fill('geheim');
    await p.click('.modal .card .btn.primary:has-text("Anlegen")'); await p.waitForTimeout(800);
    check((await p.textContent('.modal table')).includes('Anna'), 'Verwalter legt Anna an');
    await p.keyboard.press('Escape'); await p.goto(U); await p.waitForSelector('.tabs');
    await p.click('.tbtn:has-text("👤")'); await p.click('.ctxitem:has-text("Benutzer wechseln")'); await p.waitForSelector('.ucards');
    await p.click('.ucard:has-text("Anna")'); await p.fill('.ucard-pw input', 'falsch'); await p.click('.ucard-pw button'); await p.waitForTimeout(500);
    check((await p.textContent('.login-err')).includes('Passwort falsch'), 'falsches Passwort abgelehnt');
    await p.fill('.ucard-pw input', 'geheim'); await p.click('.ucard-pw button'); await p.waitForSelector('.login-who');
    check((await p.textContent('.login-who')).includes('Anna'), 'Anna hat eine eigene Übungswelt');
  } catch (e) {
    fails.push('Abbruch: ' + e.message.split('\n')[0]);
  } finally {
    await b.close();
    srv.kill();
    fs.rmSync(data, { recursive: true, force: true });
  }
  errs.forEach(e => fails.push('JS-Fehler: ' + e));
  console.log(fails.length ? '\n' + fails.length + ' Fehler:\n- ' + fails.join('\n- ') : '\nGUI-Test bestanden.');
  process.exit(fails.length ? 1 : 0);
})();
