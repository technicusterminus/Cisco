/* Objektformular für Änderungen, bei denen mehrere zusammengehörige Policies
   gemeinsam gespeichert werden müssen. Auswahl und Werte stammen aus der aktiven Fabric. */
'use strict';

async function configureObjects() {
  const objects = new Map();
  function visit(item) {
    const [cls, body] = Object.entries(item)[0];
    if (!MIT.meta[cls]?.config) return;
    objects.set(body.attributes.dn, { cls, attrs: body.attributes });
    (body.children || []).forEach(visit);
  }
  (await API.mo('uni', 'rsp-subtree=full&rsp-prop-include=config-only')).forEach(visit);

  const label = cls => SPEC[cls]?.label || MIT.meta[cls].label || cls;
  const name = dn => {
    const o = objects.get(dn);
    return label(o.cls) + ' · ' + (o.attrs.name || rnOf(dn)) + '   (' + dn + ')';
  };
  const searchable = h('input', { placeholder: 'Objektname, Typ oder Pfad suchen' });
  const target = h('select', { 'aria-label': 'Vorhandenes Objekt' });
  function filter() {
    const query = searchable.value.trim().toLowerCase();
    const current = target.value;
    clear(target);
    for (const dn of objects.keys()) {
      const title = name(dn);
      if (title.toLowerCase().includes(query)) target.appendChild(h('option', { value: dn }, title));
    }
    if (Array.from(target.options).some(o => o.value === current)) target.value = current;
  }
  searchable.oninput = filter;
  filter();
  const createType = h('select', { 'aria-label': 'Neues Objekt' });
  const create = h('button', { class: 'btn small', onclick: async () => {
    const parent = target.value;
    try {
      await MIT.load(parent);
      createDialog(parent, createType.value);
      picker.close();
    } catch (err) { errToast(err); }
  } }, 'Anlegen …');
  const createRow = h('div', { class: 'formbtns' }, h('label', null, 'Neues Objekt ', createType), create);
  const picker = modal('Konfigurationsobjekt auswählen', h('div', { class: 'form' },
    h('p', null, 'Suche zuerst den Namen aus dem Auftrag, etwa den Tenant oder eine EPG. „Eigenschaften bearbeiten“ öffnet dessen Fachdialog. Mit „Objektbaum bearbeiten“ kannst du auch untergeordnete Objekte und Beziehungen gemeinsam ändern.'),
    h('details', null, h('summary', null, 'Orientierung mit CCNA-Vorwissen'),
      h('ul', null,
        h('li', null, 'Port und VLAN: Unter Access Policies legst du den nutzbaren VLAN-Bereich und die Portauswahl fest. In der EPG verknüpfst du den Serveranschluss mit seinem VLAN.'),
        h('li', null, 'Gateway und Routingtabelle: Suche den Tenant. Die VRF trennt Routingtabellen. In der Bridge Domain liegen die Subnetze mit ihren Gateway-Adressen.'),
        h('li', null, 'Dienstfreigabe: Suche Consumer und Provider im Application Profile. Der Contract verbindet ihre Rollen. Sein Subject verweist auf den Filter für Protokoll und Port.'),
        h('li', null, 'Externer Router: Im L3Out wählst du VRF, Domain, Border Leaf, Interface und Routingprotokoll. Die externe EPG legt fest, für welche externen Präfixe die Policy gilt.'))),
    h('label', null, 'Objekt suchen ', searchable), target, createRow), [{ l: 'Abbrechen' }, { l: 'Im APIC-Baum öffnen', fn: () => App.gotoDn(target.value) },
    { l: 'Eigenschaften bearbeiten', fn: async () => {
      const dn = target.value;
      await MIT.load(dn);
      editDialog(dn);
    } }, { l: 'Objektbaum bearbeiten', primary: true, fn: () => {
      const dn = target.value;
      if (!dn) throw new Error('Wähle ein Objekt aus der Fabric.');
      editTree(dn);
    } }], { wide: true });

  const syncActions = () => {
    const buttons = picker.box.querySelectorAll('.modal-foot button');
    buttons[1].disabled = !target.value;
    buttons[2].disabled = !SPEC[objects.get(target.value)?.cls]?.fields?.length;
    buttons[3].disabled = !target.value;
    clear(createType);
    const parent = objects.get(target.value)?.cls;
    const supported = Object.keys(SPEC).filter(c => MIT.meta[c]?.config && MIT.meta[c].parents.includes(parent)
      && (SPEC[c].wizard || SPEC[c].fields?.length));
    supported.sort((a, b) => label(a).localeCompare(label(b))).forEach(c => createType.appendChild(h('option', { value: c }, label(c))));
    createRow.hidden = !supported.length;
    create.disabled = !supported.length;
  };
  target.addEventListener('change', syncActions);
  searchable.addEventListener('input', syncActions);
  syncActions();

  function editTree(dn) {
    let nextId = 0;
    function branch(cls, original, isRoot) {
      const m = MIT.meta[cls];
      const values = {};
      const children = [];
      const inputs = h('div', { class: 'form' });
      const node = h('fieldset', { class: 'config-node', 'data-class': cls, id: 'config-node-' + ++nextId }, h('legend', null, label(cls)), inputs);
      const fields = (SPEC[cls]?.fields || []).filter(f => !f.rel);
      const keys = [...new Set([...m.naming, ...Object.keys(m.attrs)])];
      for (const key of keys) {
        const field = fields.find(f => f.k === key);
        const v = original?.[key] ?? m.attrs[key] ?? '';
        const secret = /pwd|password|passphrase|secret|community|sharedkey/i.test(key) || field?.t === 'password';
        const props = { 'data-key': key, disabled: !!original && m.naming.includes(key) };
        const choices = m.enums[key];
        const input = choices ? h('select', props, [...new Set([v, ...choices])].map(x => h('option', { value: x }, x || '—')))
          : h('input', { ...props, type: secret ? 'password' : 'text', autocomplete: 'off' });
        input.value = secret ? '' : v;
        if (m.rel && key === m.rel[1] && !choices) {
          const types = [].concat(m.rel[2]);
          const list = h('datalist', { id: 'targets-' + Math.random().toString(36).slice(2) });
          const tenant = tenantOf(original?.dn || dn);
          for (const [path, obj] of objects) if (types.includes(obj.cls)) {
            if (m.rel[0] === 'name' && m.rel[3] === 'tenant' && tenant
                && !path.startsWith(tenant + '/') && !path.startsWith('uni/tn-common/')) continue;
            list.appendChild(h('option', { value: m.rel[0] === 'dn' ? path : obj.attrs.name }, name(path)));
          }
          input.setAttribute('list', list.id);
          inputs.appendChild(list);
        }
        const title = field?.l || ({ name: 'Name', descr: 'Beschreibung', tDn: 'Zielobjekt', encap: 'VLAN (Encapsulation)' }[key]) || key;
        inputs.appendChild(h('label', { class: 'frow' }, h('span', { class: 'flab' }, title + (m.naming.includes(key) ? ' *' : '')), input,
          field?.help ? h('small', { class: 'muted' }, field.help) : null));
        const state = { input, initial: input.value, changed: false };
        input.addEventListener('input', () => { state.changed = true; });
        values[key] = state;
      }
      let remove = false;
      const childHolder = h('div', { class: 'config-children' });
      const addBranch = (childCls, attrs) => {
        const child = branch(childCls, attrs, false);
        const discard = h('button', { class: 'btn small', onclick: () => {
          children.splice(children.indexOf(child), 1);
          child.node.remove();
        } }, 'Aus Entwurf entfernen');
        child.node.appendChild(discard);
        children.push(child);
        childHolder.appendChild(child.node);
      };
      if (original) {
        const existing = Array.from(objects.entries()).filter(([path]) => parentDn(path) === original.dn);
        if (existing.length) {
          const select = h('select', { 'aria-label': 'Vorhandenes Unterobjekt' }, existing.map(([path]) => h('option', { value: path }, name(path))));
          node.appendChild(h('div', { class: 'formbtns' }, select, h('button', { class: 'btn small', onclick: () => {
            if (children.some(c => c.dn === select.value)) return;
            const obj = objects.get(select.value); addBranch(obj.cls, obj.attrs);
          } }, 'Unterobjekt bearbeiten')));
        }
        if (!isRoot) {
          const del = h('input', { type: 'checkbox', onchange: () => { remove = del.checked; } });
          node.appendChild(h('label', { class: 'check' }, del, 'Objekt beim Speichern löschen'));
        }
      }
      const types = Object.keys(MIT.meta).filter(c => MIT.meta[c].config && MIT.meta[c].parents.includes(cls)).sort((a, b) => label(a).localeCompare(label(b)));
      if (types.length) {
        const select = h('select', { 'aria-label': 'Typ des neuen Unterobjekts' }, types.map(c => h('option', { value: c }, label(c) + ' (' + c + ')')));
        node.appendChild(h('div', { class: 'formbtns' }, select, h('button', { class: 'btn small', onclick: () => addBranch(select.value, null) }, 'Unterobjekt hinzufügen')));
      }
      node.appendChild(childHolder);
      function read() {
        const attrs = {};
        for (const [key, { input, initial, changed }] of Object.entries(values)) {
          if (m.naming.includes(key)) {
            if (!input.value) throw new Error(label(cls) + ': ' + key + ' fehlt.');
            attrs[key] = input.value;
          } else if (changed || input.value !== initial) attrs[key] = input.value;
        }
        if (remove) attrs.status = 'deleted';
        return mo(cls, attrs, ...(remove ? [] : children.map(c => c.read())));
      }
      return { node, read, dn: original?.dn };
    }
    const obj = objects.get(dn);
    const root = branch(obj.cls, obj.attrs, true);
    const dialog = modal('Objekt und Beziehungen konfigurieren', h('div', null, h('p', null, dn), root.node),
      [{ l: 'Abbrechen' }, { l: 'Änderungen speichern', primary: true, fn: async () => {
        await API.postMo(dn, root.read());
        await App.refreshState();
        toast('Konfiguration gespeichert');
      } }], { wide: true });
    dialog.box.querySelector('.modal-body').addEventListener('keydown', event => {
      if (event.key === 'Enter' && event.target.tagName === 'INPUT') event.stopPropagation();
    });
  }
}
