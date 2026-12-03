/* Dialogabnahme: Konfiguration ausschließlich über sichtbare Felder und Schaltflächen. */
'use strict';
const assert = require('node:assert/strict');
const { main, go, grade, setup, flow } = require('./curriculum');
const modal = page => page.locator('.modal').last();
const button = (area, name) => area.getByRole('button', { name, exact: true });
async function save(page) {
  const dialog = modal(page);
  await dialog.locator('.modal-foot .primary').click();
  await page.waitForFunction(() => !document.querySelector('.modal') || document.querySelector('.modal-err')?.textContent);
  if (await dialog.count()) throw new Error(await dialog.locator('.modal-err').innerText());
}
async function fill(control, value) {
  const tag = await control.evaluate(e => e.tagName);
  if (tag === 'SELECT') await control.selectOption(String(value));
  else await control.fill(String(value));
}
async function field(dialog, label, value) {
  await fill(dialog.getByLabel(label, { exact: false }).first(), value);
}
async function openLab(page, lab) {
  await go(page, 'sim', 'labs');
  const row = page.locator('.labrow').filter({ has: page.locator('.labrow-t > b', { hasText: lab.title }) });
  await row.getByRole('button', { name: 'Starten' }).click();
  await modal(page).locator('.modal-foot .primary').click();
  if (lab.fabric === 'factory') await setup(page, lab.solutionConfig.find(([key]) => key === '#setup')[1]);
  else await page.locator('.card.lab').filter({ hasText: lab.title }).waitFor();
}
async function objectForm(page, path, tree) {
  await go(page, 'sim', 'labs');
  await button(page, 'Konfigurationsobjekte bearbeiten').click();
  const select = modal(page).getByLabel('Vorhandenes Objekt', { exact: true });
  const [cls, body] = Object.entries(tree)[0];
  // Modellwissen wird nur zum Zuordnen der Testwerte zu den sichtbaren Formularen verwendet.
  const meta = await page.evaluate(() => MIT.meta);
  const rn = (c, a) => meta[c].rn.replace(/\{(\w+)\}/g, (_, k) => a[k]);
  const token = rn(cls, body.attributes);
  const target = path === token || path.endsWith('/' + token) || meta[cls].naming.some(k => !body.attributes[k]) ? path : path + '/' + token;
  const options = await select.locator('option').evaluateAll(os => os.map(o => o.value));
  const root = options.includes(target) ? target : path;
  await select.selectOption(root);
  await button(modal(page), 'Objektbaum bearbeiten').click();
  const form = modal(page);
  async function assign(node, c, b, dn) {
    for (const [k, v] of Object.entries(b.attributes)) {
      if (k === 'status' && v === 'deleted') {
        await node.locator(':scope > label.check input').check();
        return;
      }
      const input = node.locator(':scope > .form > label > [data-key="' + k + '"]');
      if (!(await input.isDisabled())) await fill(input, v);
    }
    for (const sub of b.children || []) {
      const [child, childBody] = Object.entries(sub)[0];
      await add(node, child, childBody, dn + '/' + rn(child, childBody.attributes));
    }
  }
  async function add(node, c, b, dn) {
    const existing = node.locator(':scope > .formbtns > select[aria-label="Vorhandenes Unterobjekt"]');
    if (await existing.count() && await existing.locator('option').evaluateAll((os,d) => os.some(o => o.value === d), dn)) {
      await existing.selectOption(dn);
      await node.locator(':scope > .formbtns').getByText('Unterobjekt bearbeiten', { exact: true }).click();
    } else {
      await node.locator(':scope > .formbtns > select[aria-label="Typ des neuen Unterobjekts"]').selectOption(c);
      await node.locator(':scope > .formbtns').getByText('Unterobjekt hinzufügen', { exact: true }).click();
    }
    const id = await node.locator(':scope > .config-children > fieldset').last().getAttribute('id');
    await assign(page.locator('#' + id), c, b, dn);
  }
  const node = form.locator('.config-node').first();
  if (root === target) await assign(node, cls, body, target);
  else await add(node, cls, body, target);
  await save(page);
}
async function pick(page, dn, action) {
  await go(page, 'sim', 'labs');
  await button(page, 'Konfigurationsobjekte bearbeiten').click();
  const d = modal(page);
  await d.getByPlaceholder('Objektname, Typ oder Pfad suchen').fill(dn);
  await d.getByLabel('Vorhandenes Objekt', { exact: true }).selectOption(dn);
  await button(d, action).click();
}

async function createUnder(page, parent, cls) {
  await go(page, 'sim', 'labs');
  await button(page, 'Konfigurationsobjekte bearbeiten').click();
  const d = modal(page);
  await d.getByLabel('Vorhandenes Objekt', { exact: true }).selectOption(parent);
  await d.getByLabel('Neues Objekt', { exact: true }).selectOption(cls);
  await button(d, 'Anlegen …').click();
}
async function tenantLab(page) {
  await go(page, 'tenants', 'all');
  await button(page, '+ Add Tenant').click();
  await modal(page).getByLabel('Name *', { exact: true }).fill('Shop');
  await rows(modal(page), 'VRF', [['Prod']]);
  await save(page);
  for (const [epg, subnet] of [['Web', '10.10.10.1/24'], ['App', '10.10.20.1/24']]) {
    await createUnder(page, 'uni/tn-Shop', 'fvBD');
    const d = modal(page);
    await d.getByLabel('Name *', { exact: true }).fill('BD-' + epg);
    await field(d, 'VRF', 'Prod');
    await button(d, 'Next').click();
    await rows(d, 'Subnets', [[subnet, 'private']]);
    await button(d, 'Next').click();
    await save(page);
  }
  await createUnder(page, 'uni/tn-Shop', 'fvAp');
  await modal(page).getByLabel('Name *', { exact: true }).fill('Webshop');
  await save(page);
  for (const [epg, node, port, vlan] of [['Web', '101', 'eth1/1', 'vlan-110'], ['App', '102', 'eth1/2', 'vlan-120']]) {
    await createUnder(page, 'uni/tn-Shop/ap-Webshop', 'fvAEPg');
    const d = modal(page);
    await d.getByLabel('Name *', { exact: true }).fill(epg);
    await field(d, 'Bridge Domain', 'BD-' + epg);
    await rows(d, 'Associate to Domain Profiles', [['uni/phys-PhysDom-Server', 'immediate']]);
    await d.getByLabel('Statically Link with Leaves/Paths').check();
    await button(d, 'Next').click();
    const paths = d.locator('.frow').filter({ has: page.locator('label.flab', { hasText: /^Paths$/ }) });
    await paths.getByTitle('Zeile hinzufügen').click();
    await paths.locator('.pathw select').nth(1).selectOption(node);
    await paths.locator('.pathw select').nth(2).selectOption(port);
    await paths.getByPlaceholder('vlan-10').fill(vlan);
    await save(page);
  }
}

async function routedLab(page, tenant, bgp) {
  const tn = 'uni/tn-Shop';
  const name = bgp ? 'ISP' : 'WAN';
  await objectForm(page, 'uni', { fvTenant: { ...tenant, children: tenant.children.filter(c => !c.l3extOut) } });
  await createUnder(page, tn, 'l3extOut');
  const d = modal(page);
  await d.getByLabel('Name *', { exact: true }).fill(name);
  await field(d, 'VRF', 'Prod'); await field(d, 'L3 Domain', 'uni/l3dom-L3Dom-' + name);
  await d.getByLabel(bgp ? 'BGP' : 'OSPF', { exact: true }).check();
  if (!bgp) await field(d, 'OSPF Area ID', '0.0.0.1');
  await button(d, 'Next').click();
  const node = bgp ? '104' : '103', port = bgp ? '47' : '48';
  await field(d, 'Node Profile Name', 'border'); await field(d, 'Interface Profile Name', 'eth' + port);
  if (bgp) await d.getByLabel('Sub-Interface', { exact: true }).check();
  await rows(d, 'Nodes', [['topology/pod-1/node-' + node, '1.1.1.' + node]]);
  const path = d.locator('.pathw select');
  await path.nth(1).selectOption(node); await path.nth(2).selectOption('eth1/' + port);
  await d.getByPlaceholder('172.16.0.1/30').fill(bgp ? '172.16.1.1/30' : '172.16.0.1/30');
  if (bgp) await d.getByPlaceholder('vlan-300').fill('301');
  else await d.locator('.rowsw tbody tr').filter({ has: page.locator('.pathw') }).locator('td').nth(3).locator('input').fill('1500');
  await button(d, 'Next').click();
  if (bgp) await rows(d, 'BGP Peer Connectivity', [['172.16.1.2', '65100']]);
  await button(d, 'Next').click();
  await d.getByPlaceholder('Internet').fill('Internet');
  if (bgp) {
    await d.getByLabel('Default EPG for all external networks').uncheck();
    await rows(d, 'Subnets', [['0.0.0.0/0'], ['172.16.1.0/30']]);
  }
  await save(page);
  await createUnder(page, tn + '/out-' + name + '/instP-Internet', 'fvRsProv');
  await field(modal(page), 'Contract', bgp ? 'web-to-isp' : 'web-to-internet');
  await save(page);
}

async function epgAction(page, dn, action) {
  await pick(page, dn, 'Im APIC-Baum öffnen');
  await page.locator('.tn.sel > .tnrow').click({ button: 'right' });
  await page.locator('.ctxmenu').getByText(action, { exact: true }).click();
}

async function editPorts(page, dn, lo, hi) {
  await pick(page, dn, 'Eigenschaften bearbeiten');
  const d = modal(page);
  await field(d, 'Destination Port / Range From', lo);
  await field(d, 'Destination Port / Range To', hi);
  await save(page);
}

async function deployPort(page, dn, binding) {
  await epgAction(page, dn, 'Deploy Static EPG on PC, VPC, or Interface');
  const d = modal(page);
  const [, node, port] = binding.tDn.match(/paths-(\d+)\/pathep-\[(eth[\d/]+)\]/);
  const path = d.locator('.pathw select');
  await path.nth(1).selectOption(node);
  await path.nth(2).selectOption(port);
  await field(d, 'Port Encap', binding.encap);
  await save(page);
}

async function attachDomain(page, dn, binding) {
  const virtual = binding.tDn.includes('vmmp-');
  await epgAction(page, dn, virtual ? 'Add VMM Domain Association' : 'Add Physical Domain Association');
  await field(modal(page), 'Domain', binding.tDn);
  await save(page);
}
async function register(page, a) {
  await page.evaluate(() => App.go('fabric', 'inventory', 'membership'));
  await page.getByText(/^Nodes Pending Registration/).click();
  const row = page.locator('.work tr').filter({ hasText: a.serial });
  await button(row, 'Register').click();
  const d = modal(page);
  await field(d, 'Node ID', a.nodeId); await field(d, 'Node Name', a.name);
  if (a.nodeType) await field(d, 'Node Type', a.nodeType);
  if (a.extPoolId) await field(d, 'Remote Pool ID', a.extPoolId);
  await save(page);
}
async function ipn(page, body) {
  await go(page, 'sim', 'ipn');
  const card = page.locator('.card').filter({ has: page.locator('.card-h', { hasText: body.name }) }).last();
  await button(card, 'Bearbeiten').click();
  if (body.mtu) await field(modal(page), 'MTU', body.mtu);
  if (body.relay) await field(modal(page), 'DHCP Relay', body.relay);
  await save(page);
}
async function rows(dialog, label, matrix) {
  const wrap = dialog.locator('.frow').filter({ has: dialog.page().locator('label.flab', { hasText: new RegExp('^' + label + '$') }) });
  const lines = wrap.locator('tbody tr');
  while (await lines.count() > matrix.length) await lines.last().getByTitle('Zeile entfernen').click();
  while (await lines.count() < matrix.length) await wrap.getByTitle('Zeile hinzufügen').click();
  for (const [i, vals] of matrix.entries()) for (const [j, v] of vals.entries()) {
    if (v !== undefined) await fill(lines.nth(i).locator('td').nth(j).locator('input,select').first(), v);
  }
}
async function ndo(page, b) {
  await go(page, 'sim', 'ndo');
  if (b.op === 'deployInfra') return button(page, 'Deploy').click();
  if (b.op === 'deploy') return button(page.locator('.work tr').filter({ hasText: b.name }), 'Deploy to sites').click();
  if (b.op === 'onboard') {
    await button(page, '+ Add Site (lokaler APIC)').click();
    await field(modal(page), 'Passwort', b.pwd); await field(modal(page), 'Site ID', b.siteId);
  } else if (b.op === 'infra') {
    await button(page.locator('.card').filter({ has: page.locator('.card-h', { hasText: 'Infra Configuration' }) }), 'Bearbeiten').click();
    await field(modal(page), 'OSPF Area', b.infra.area);
    await field(modal(page), 'Overlay Unicast TEP', b.infra.ucastTep);
    await rows(modal(page), 'Spines', b.infra.spines.map(s => [s.node, s.port, s.ip, s.evpnRid]));
  } else {
    await button(page, '+ Template').click();
    const d = modal(page), t = b.template;
    await field(d, 'Template', t.name); await field(d, 'Tenant', t.tenant);
    await d.getByLabel('lokale Site').setChecked(t.sites.includes('local'));
    await d.getByLabel('DC-HAM').setChecked(t.sites.includes('DC-HAM'));
    await rows(d, 'VRFs', t.vrfs.map(v => [v]));
    await rows(d, 'Bridge Domains', t.bds.map(x => [x.name, x.vrf, x.subnet, x.l2stretch ? 'yes' : 'no', x.bum ? 'yes' : 'no']));
    await rows(d, 'EPGs', t.aps.flatMap(a => a.epgs.map(e => [a.name,e.name,e.bd,e.cons.join(','),e.prov.join(',')])));
    await rows(d, 'Contracts', t.contracts.map(c => [c.name,c.filter]));
  }
  await save(page);
}
async function serviceGraph(page, tenant) {
  const parts = tenant.children.filter(o => !o.vnsLDevCtx && !o.vzBrCP);
  await objectForm(page, 'uni', { fvTenant: { attributes: tenant.attributes, children: parts } });
  const root = 'uni/tn-Shop';
  await pick(page, root + '/AbsGraph-FW-Graph', 'Im APIC-Baum öffnen');
  await page.locator('.work').getByTitle('Actions', { exact: true }).first().click();
  await page.getByText('Apply L4-L7 Service Graph Template', { exact: true }).click();
  const d = modal(page);
  await field(d, 'Consumer EPG', root + '/ap-Webshop/epg-Web');
  await field(d, 'Provider EPG', root + '/ap-Webshop/epg-App');
  await field(d, 'Contract / Subject', root + '/brc-web-to-app/subj-subj');
  await button(d, 'Next').click();
  for (const [i, side] of ['Ext', 'Int'].entries()) {
    await d.getByLabel(/^BD/).nth(i).selectOption(root + '/BD-BD-FW-' + side);
    await d.getByLabel('Redirect Policy').nth(i).selectOption(root + '/svcCont/svcRedirectPol-PBR-' + side);
    await d.getByLabel('Cluster Interface').nth(i).selectOption(root + '/lDevVip-FW1/lIf-' + ['consumer', 'provider'][i]);
  }
  await save(page);
}
async function connectFabric(page, pod) {
  await page.evaluate(() => App.go('fabric', 'inventory', 'inv-qs'));
  await button(page, pod ? 'Add Pod (IPN-Anbindung)' : 'Add Remote Leaf').click();
  const d = modal(page);
  await d.locator('.modal-foot .primary').click();
  await d.locator('.modal-err').getByText(/Pflichtfeld/).waitFor();
  if (pod) {
    await rows(d, 'Spine-Interfaces zum IPN .*', [
      ['201', '1', 'eth1/32', '192.168.1.1/30'],
      ['202', '1', 'eth1/32', '192.168.1.5/30'],
      ['203', '2', 'eth1/32', '192.168.2.1/30'],
      ['204', '2', 'eth1/32', '192.168.2.5/30'],
    ]);
  } else await field(d, 'Uplink-IP', '192.168.3.1/30');
  await save(page);
}
async function exercise(page, lab) {
  await openLab(page, lab);
  if (lab.id.startsWith('01-')) {
    const plan = page.locator('.card.lab table').filter({ has: page.getByRole('columnheader', { name: 'Seriennummer' }) });
    assert.equal(await plan.locator('tbody tr').count(), 6);
  }
  assert.equal((await grade(page)).passed, false);
  const pod = lab.id.startsWith('29-');
  const remoteLeaf = lab.id.startsWith('30-');
  if (pod || remoteLeaf) await connectFabric(page, pod);
  for (const [key, body] of lab.solutionConfig) {
    if (pod && (body.fvTenant || body.fabricSetupPol)) continue;
    if (remoteLeaf && (body.fabricSetupP || body.fabricPodConnP || body.fabricNodeIdentP || body.l3extOut)) continue;
    if (key === '#setup') continue;
    if (lab.id.startsWith('16-') && body.fvTenant) {
      await serviceGraph(page, body.fvTenant);
      continue;
    }
    if (lab.id.startsWith('03-')) { await tenantLab(page); continue; }
    if (['06', '09'].includes(lab.id.slice(0, 2)) && body.fvTenant) {
      await routedLab(page, body.fvTenant, lab.id.startsWith('09-')); continue;
    }
    if (key === '#ipn') {
      await ipn(page, body);
      if (body.name === 'isn1') {
        await go(page, 'sim', 'ndo');
        await page.getByText('Infra zwischen den Sites ok', { exact: false }).waitFor();
        assert.equal(await page.getByText('FULL', { exact: true }).count(), 2);
      }
    } else if (key === '#ndo') {
      await ndo(page, body);
      if (body.op === 'deployInfra') {
        await page.getByText('EXSTART', { exact: true }).first().waitFor();
        assert.equal(await page.getByText('EXSTART', { exact: true }).count(), 2);
      }
    }
    else if (key === '#snapshot') {
      await go(page, 'admin', 'rollback');
      if (body.op === 'create') {
        await button(page, '+ Create a snapshot now').click();
        await field(modal(page), 'Name', body.name);
      } else await button(page.locator('tr').filter({ hasText: body.name }), 'Rollback').click();
      await save(page);
    } else if (key === '#monitor-test') {
      await go(page, 'sim', 'servers'); await button(page, body.severity).click();
    } else if (key === '#change') {
      await objectForm(page, ...body);
      assert.notEqual(await flow(page, { src: 'web1', dst: 'app1', proto: 'tcp', port: 443 }), 'ALLOW');
    }
    else if (body.vzEntry && Object.hasOwn(body.vzEntry.attributes, 'dFromPort')) {
      const a = body.vzEntry.attributes;
      await editPorts(page, key, a.dFromPort, a.dToPort);
    } else if (lab.id.startsWith('49-')) {
      await attachDomain(page, key + '/epg-App', body.fvAp.children[0].fvAEPg.children[0].fvRsDomAtt.attributes);
    } else if (body.fvAEPg?.children?.length === 1 && body.fvAEPg.children[0].fvRsDomAtt) {
      await attachDomain(page, key, body.fvAEPg.children[0].fvRsDomAtt.attributes);
    } else if (body.fvAEPg?.children?.length === 1 && body.fvAEPg.children[0].fvRsPathAtt) {
      await deployPort(page, key, body.fvAEPg.children[0].fvRsPathAtt.attributes);
    } else if (lab.id.startsWith('28-') && body.fvAEPg?.attributes.prio) {
      await pick(page, key, 'Eigenschaften bearbeiten');
      await field(modal(page), 'QoS Class', body.fvAEPg.attributes.prio);
      await save(page);
    } else if (lab.id.startsWith('28-') && body.epLoopProtectP) {
      await pick(page, 'uni/infra/epCtrlP-default', 'Eigenschaften bearbeiten');
      await modal(page).getByLabel('Admin State').check();
      await save(page);
    } else if (body.fvCtx?.attributes.ipDataPlaneLearning) {
      await pick(page, key, 'Eigenschaften bearbeiten');
      const row = modal(page).locator('.frow').filter({ hasText: 'IP Data-plane Learning' });
      await row.getByLabel('Disabled', { exact: true }).check();
      await save(page);
    } else if (body.fabricNodeIdentP) await register(page, body.fabricNodeIdentP.attributes);
    else await objectForm(page, key, body);
    if (lab.id.startsWith('24-')) {
      // Warten, bis die laufende Upgradegruppe abgeschlossen ist.
      await page.waitForFunction(() => !App.state.upgrading, null, { timeout: 180000 });
    }
  }
  if (/^(49|50)-/.test(lab.id)) {
    for (const [port, allowed] of [[8080, true], [22, false]]) {
      assert.equal((await flow(page, { src: 'web-vm1', dst: 'app-vm1', proto: 'tcp', port })) === 'ALLOW', allowed);
    }
  }
  const final = await grade(page);
  assert.ok(final.passed, final.text);
  console.log('Dialoge OK', lab.id);
}
main(exercise, 50).catch(e => { console.error(e); process.exitCode = 1; });
