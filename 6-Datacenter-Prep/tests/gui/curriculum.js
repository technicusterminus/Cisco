/* Browser-Abnahme für Labs 00–48. Aufruf: node tests/gui/curriculum.js [erste Nummer] [letzte Nummer].
   PYTHON und CHROMIUM_PATH können lokale Programme auswählen. Daten bleiben im temporären Benutzerprofil. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const net = require('node:net');
const { spawn } = require('node:child_process');
const { chromium } = require('playwright');

async function go(page, tab, sub) {
  await page.evaluate(([t, s]) => App.go(t, s), [tab, sub]);
}

async function flow(page, test) {
  await go(page, 'ops', 'vis');
  const panel = page.locator('.traffic');
  for (const [index, peer] of [test.src, test.dst].entries()) {
    const sel = panel.locator('select').nth(index);
    const listed = await sel.locator('option').evaluateAll(opts => opts.map(o => o.value));
    await sel.selectOption(listed.includes(peer) ? peer : '__ip');
    if (!listed.includes(peer)) await panel.locator('input').nth(index).fill(peer);
  }
  await panel.locator('select').nth(2).selectOption(test.proto || 'icmp');
  await panel.getByPlaceholder('Port', { exact: true }).fill(String(test.port || ''));
  await panel.getByRole('button', { name: 'Start' }).click();
  const verdict = await page.locator('.trace .verdict').innerText();
  if (verdict.includes('ALLOW')) return 'ALLOW';
  return page.locator('.trace-cause code').innerText();
}

async function grade(page) {
  await go(page, 'sim', 'labs');
  await page.getByRole('button', { name: 'Lab prüfen' }).click();
  const result = page.locator('.card.lab .trace');
  await result.waitFor();
  return { passed: (await result.locator('.verdict').innerText()).includes('✔'), text: await result.innerText() };
}

async function setup(page, answers) {
  const { questions } = await page.evaluate(() => fetch('/sim/setup').then(r => r.json()));
  const send = async (prompt, answer) => {
    await page.waitForFunction(prompt => document.querySelector('.term-pr')?.textContent.includes(prompt), prompt);
    await page.locator('.term-in').fill(answer);
    await page.locator('.term-in').press('Enter');
  };
  for (const [key, , prompt] of questions) {
    if (key === 'standby' && answers.ctrlCount === '1') continue;
    await send(key === 'pwd' ? 'Enter the password' : prompt, answers[key]);
    if (key === 'pwd') await send('Reenter the password', answers[key]);
  }
  await send('edit the configuration', 'n');
  await page.locator('.login-who').waitFor();
  await page.fill('input[type=password]', answers.pwd);
  await page.click('text=Login');
  await page.locator('.tabs').waitFor();
}

async function apply(page, changes, firmware) {
  await page.evaluate(async ({ changes, firmware }) => {
    for (const [dn, body] of changes) {
      switch (dn) {
        case '#setup': break; // über die serielle Konsole erledigt
        case '#ndo': await API.sim('ndo', body); break;
        case '#ipn': await API.sim('ipn', { router: body }); break;
        case '#snapshot': await API.sim('snapshots', body); break;
        case '#change': await API.postMo(...body); break;
        case '#monitor-test': await API.sim('monitors', { ...body, op: 'test' }); break;
        default: await API.postMo(dn, body);
      }
      if (firmware) {
        // Der APIC sperrt während des Upgrades weitere Schreibzugriffe.
        for (let step = 0; step < 20 && (await API.sim('state')).upgrading; step++) await API.sim('clock', { seconds: 60 });
      }
    }
    await App.refreshState();
  }, { changes, firmware });
}

async function exercise(page, lab) {
  await go(page, 'sim', 'labs');
  const row = page.locator('.labrow').filter({ has: page.locator('.labrow-t > b', { hasText: lab.title }) });
  await row.getByRole('button', { name: 'Starten' }).click();
  await page.locator('.modal .btn.primary').click();
  if (lab.fabric === 'factory') {
    assert.match(await page.locator('.setuplab').innerText(), /TEP-Pool/);
    await setup(page, lab.solutionConfig.find(([dn]) => dn === '#setup')[1]);
  } else {
    const card = page.locator('.card.lab').filter({ hasText: lab.title });
    await card.waitFor();
    assert.ok((await card.innerText()).includes(lab.firstStep.text));
    await card.getByRole('button', { name: lab.firstStep.label, exact: true }).first().click();
    if (lab.firstStep.view[0] === 'cli') await page.locator('.term.floating').waitFor();
    else await page.waitForFunction(([t,s]) => App.tab === t && App.sub === s, lab.firstStep.view);
    await page.waitForFunction(() => document.querySelector('.work')?.innerText.trim().length > 10);
  }
  // Sichtbare Belege in den Ansichten, in denen ein Traffic-Test allein keine Diagnose erlaubt.
  const id = lab.id.slice(0, 2);
  if (id === '01') await page.getByText(/^Nodes Pending Registration/).click();
  const evidence = {
    '01': ['Fabric Membership', 'SAL'], '03': ['web1', 'app1'], '05': ['db1'],
    '06': ['wan1', 'down'], '08': ['common', 'mgmt'], '09': ['isp1', '65100'],
    '12': ['vcsa01', 'Distributed Port Groups'], '17': ['core1'], '19': ['branch1'], '20': ['vrtr1'],
    '21': ['192.168.10.40', 'netadmin'], '22': ['RADIUS'], '24': ['6.0(5h)'],
    '25': ['Shop-Nightly'], '26': ['192.168.10.60', '192.168.10.61'], '27': ['pc1', 'pc2'],
    '28': ['cat-lager'], '29': ['ipn1'], '30': ['wan-rl'], '31': ['DC-HAM', 'nicht onboardet'],
    '35': ['tcp/8443', 'Shop:Webshop:App'], '36': ['leaf101 eth1/6', 'app2'],
    '44': ['F0467', 'epg-App', 'vlan-250'], '47': ['encap-already-in-use', 'vlan-120', 'eth1/4'],
  };
  for (const text of evidence[id] || []) {
    await page.waitForFunction(text => document.querySelector('.work')?.innerText.includes(text), text);
  }
  if (id === '10') {
    const cli = page.locator('.term.floating');
    await cli.locator('select').selectOption('leaf101');
    await cli.locator('input').fill('show ntp peer-status');
    await cli.locator('input').press('Enter');
    await cli.getByText(/Total peers : 0/).waitFor();
    await cli.locator('button.x').click();
  }
  if (id === '37') {
    assert.equal(await flow(page, { src: 'web1', dst: 'web3', proto: 'icmp' }), 'LINK_DOWN');
  }
  const tests = lab.checks.filter(c => c.type === 'traffic');
  const before = [];
  for (const t of tests) before.push(await flow(page, t));
  assert.equal((await grade(page)).passed, false, 'Ausgangszustand bereits bestanden');
  if (lab.id.startsWith('24-')) await page.evaluate(() => API.sim('settings', { upgradeSeconds: 5 }));
  if (id === '37') assert.deepEqual(before, ['PORT_ADMIN_DOWN', 'POLICY_IMPLICIT_DENY', 'LINK_DOWN']);
  if (id === '48') assert.deepEqual(before, ['EP_IP_STANDBY']);
  if (id === '07') {
    await go(page, 'system', 'faults');
    const faults = await page.locator('.work').innerText();
    for (const token of ['invalid-vlan', 'invalid-path', 'BD-Bakup']) assert.ok(faults.includes(token), token);
    const service = tests.find(t => t.src === 'web1' && t.port === 80);
    const fixes = lab.solutionConfig;
    await apply(page, [fixes[3]]); // Erst mit erreichbarem Gateway wird die Policy beobachtbar.
    assert.equal(await flow(page, service), 'POLICY_IMPLICIT_DENY');
    await apply(page, [fixes[2]]);
    assert.match(await flow(page, service), /^POLICY_/);
    await apply(page, [fixes[0], fixes[1], fixes[4], fixes[5]]);
  } else if (id === '41') {
    assert.equal(before[0], 'ROUTE_MISSING');
    await apply(page, lab.solutionConfig.slice(0, 1));
    assert.equal(await flow(page, tests[0]), 'POLICY_IMPLICIT_DENY');
    await apply(page, lab.solutionConfig.slice(1));
  } else {
    await apply(page, lab.solutionConfig, id === '24');
  }
  const result = await grade(page);
  assert.ok(result.passed, result.text);
  for (const t of tests) {
    const reason = await flow(page, t);
    assert.equal(reason === 'ALLOW', t.expect !== false, t.desc + ': ' + reason);
    if (t.reason) assert.ok(reason.startsWith(t.reason), t.desc + ': ' + reason);
  }
  console.log(lab.id, 'OK', tests.length + ' Flüsse vorher/nachher', [...new Set(before)].join(', '));
}

async function main(runLab = exercise, lastLab = 48) {
  const root = path.resolve(__dirname, '../..');
  const data = fs.mkdtempSync(path.join(os.tmpdir(), 'aci-curriculum-'));
  const port = await new Promise(resolve => { const server = net.createServer(); server.listen(0, '127.0.0.1', () => {
    const p = server.address().port; server.close(() => resolve(p));
  }); });
  const server = spawn(process.env.PYTHON || 'python3', ['start.py', '--no-browser', '--port', String(port), '--data', data, '--discovery', '0'], { cwd: root, stdio: 'ignore' });
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
    const page = await browser.newPage();
    page.setDefaultTimeout(10000);
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    const url = 'http://127.0.0.1:' + port;
    for (let n = 0; n < 50; n++) {
      try { await fetch(url); break; } catch { await new Promise(r => setTimeout(r, 100)); }
    }
    await page.goto(url);
    await page.click('.ucard:has-text("standard")');
    await page.fill('input[type=password]', 'admin'); await page.click('text=Login');
    await page.locator('.tabs').waitFor();
    const dir = path.join(root, 'labs');
    for (const file of fs.readdirSync(dir).sort()) {
      const n = Number(file.slice(0, 2));
      if (n < Number(process.argv[2] || 0) || n > Number(process.argv[3] || lastLab)) continue;
      const lab = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
      try { await runLab(page, lab); } catch (e) { errors.push(lab.id + ': ' + e.message); console.error(errors.at(-1)); await page.reload(); await page.locator('.tabs').waitFor(); }
    }
    assert.deepEqual(errors, []);
  } finally {
    if (browser) await browser.close();
    server.kill();
    fs.rmSync(data, { recursive: true, force: true });
  }
}
module.exports = { main, setup, go, grade, flow };
if (require.main === module) main().catch(e => { console.error(e); process.exitCode = 1; });
