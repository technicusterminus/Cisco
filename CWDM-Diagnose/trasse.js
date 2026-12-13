"use strict";
const el = id => document.getElementById(id);
const sides = ["links", "rechts"];
const labels = {up:"Up", down:"Down", unknown:"Unklar", admin:"Gesperrt"};
const aliases = {gi:"gigabitethernet",te:"tengigabitethernet",tw:"twogigabitethernet",twe:"twentyfivegige",fo:"fortygigabitethernet",hu:"hundredgige",fa:"fastethernet"};
let inv, ports, source, editing;
let duration = "unbekannt";
const hosts = data => [data.links, ...data.standorte.map(s => s.host), data.rechts];
const pair = (site, side) => [inv[side]+" "+site[side].core_port, site.host+" "+site[side].switch_port];
const pairs = () => inv.standorte.flatMap(site => sides.map(side => pair(site,side)));
function validate(data) {
  if (!Array.isArray(data.standorte) || !data.standorte.length) throw Error("Mindestens ein Switch ist erforderlich.");
  const used = new Set();
  for (const host of hosts(data)) {
    if (typeof host !== "string" || !/^[a-z0-9][a-z0-9.:-]*$/i.test(host) || used.has(host.toLowerCase())) throw Error("Gerätename fehlt, ist ungültig oder doppelt.");
    used.add(host.toLowerCase());
  }
  for (const site of data.standorte) for (const side of sides) {
    for (const [host,port] of [[data[side],site[side]?.core_port],[site.host,site[side]?.switch_port]]) {
      const match = /^([a-z][a-z-]*)(\d+(?:\/\d+)*)$/i.exec(port);
      if (!match) throw Error("Ungültiger Port an "+host);
      const prefix = match[1].toLowerCase();
      const key = host+" "+(Object.hasOwn(aliases,prefix) ? aliases[prefix] : prefix)+match[2];
      if (used.has(key)) throw Error("Port doppelt belegt: "+host+" "+port);
      used.add(key);
    }
  }
}
function states(site,side) {
  return pair(site,side).map(key => ports[key]?.state || "unknown");
}
function classify(values) {
  const known = new Set(values.filter(x => x !== "unknown"));
  if (known.has("admin")) return "admin";
  return known.size === 1 ? [...known][0] : "unknown";
}
function diagnose(matrix) {
  const gaps = [];
  if (matrix.flat().includes("down")) {
    for (let gap=0; gap<=matrix.length; gap++) {
      if (matrix.every(([l,r],i) =>
        (l !== "up" && l !== "down" || (l === "down") === (gap <= i)) &&
        (r !== "up" && r !== "down" || (r === "down") === (gap > i)))) gaps.push(gap);
    }
  }
  return gaps;
}
function node(tag, text, cls) {
  const item = document.createElement(tag);
  item.textContent = text;
  if (cls) item.className = cls;
  return item;
}
function render() {
  const sites = inv.standorte;
  const names = hosts(inv);
  const matrix = sites.map(site => sides.map(side => classify(states(site,side))));
  const gaps = diagnose(matrix);
  el("source").textContent = source+(typeof duration==="number"?" · "+duration+" s":"");
  el("count").textContent = sites.length+" Switch"+(sites.length===1?"":"es")+" · 2 Cores";
  const track = node("div","","track");
  names.forEach((name,i) => {
    if (i) {
      const gap = node("div","","gap");
      if (gaps.includes(i-1)) {
        gap.classList.add("fault");
        gap.append(node("b","ϟ"));
        gap.title = names[i-1]+" ↔ "+name;
      }
      track.append(gap);
    }
    const core = i===0 || i===names.length-1;
    const box = node("div","",core?"device core":"device");
    const handle = node(core?"span":"button",core?"":"⠿","handle");
    handle.style.height = "30px";
    if (!core) {
      box.dataset.index = i-1;
      handle.setAttribute("aria-label",name+" verschieben");
      handle.onpointerdown = event => startDrag(event,i-1);
      handle.onkeydown = event => {
        if (["ArrowLeft","ArrowRight"].includes(event.key)) {
          event.preventDefault();
          move(i-1, i-1+(event.key==="ArrowLeft"?-1:1));
        }
      };
    }
    const button = node("button",name);
    button.title = name+" bearbeiten";
    button.onclick = () => edit(i-1);
    const rack = node("div","","rack");
    if (!core) {
      const lights = matrix[i-1].map((value,j)=>{
        const light = node("i","",value==="admin"?"unknown":value);
        light.title = sides[j]+" · "+labels[value];
        return light;
      });
      rack.append(...lights);
      rack.onpointerdown = event => startDrag(event,i-1);
    }
    box.append(handle,rack,button,node("small",core?(i?"Core rechts":"Core links"):"Switch"));
    track.append(box);
  });
  el("route").replaceChildren(track);
  const result = el("result");
  const down = matrix.flat().includes("down");
  const incomplete = matrix.flat().some(x => !["up","down"].includes(x)) ||
    pairs().flat().some(key => !ports[key] || ports[key].state==="unknown");
  const title = gaps.length===1 ? "Vermutete Unterbrechung" : gaps.length ? "Mehrere mögliche Abschnitte" :
    down ? "Kein eindeutiges Einzelbruchmuster" : incomplete ? "Messwerte unvollständig" : "Alle Uplinks aktiv";
  const detail = gaps.length ? gaps.map(g => names[g]+" ↔ "+names[g+1]).join("   ·   ") :
    down ? "Prüfe Reihenfolge, einzelne Optiken und die beiden Portenden." :
    incomplete ? "Ergänze die Uplink-Zustände oder importiere eine Messung." : "Aktuell gibt es keinen physischen Down-Befund.";
  result.className = down?"alert":incomplete?"":"good";
  const report = node("div","");
  report.append(node("h2",title),node("p",detail));
  if (down && incomplete) report.append(node("p","Einige Messwerte fehlen oder widersprechen sich."));
  result.replaceChildren(report);
  el("left").textContent = "Zu "+inv.links;
  el("right").textContent = "Zu "+inv.rechts;
  el("rows").replaceChildren();
  sites.forEach((site,i) => {
    const row = node("tr","");
    row.append(node("td",site.host));
    sides.forEach((side,j) => {
      const cell = node("td","");
      const select = node("select","",matrix[i][j]);
      select.setAttribute("aria-label",site.host+" nach "+side);
      for (const [state,label] of Object.entries(labels)) select.add(new Option(label,state));
      select.value = matrix[i][j];
      const ends = pair(site,side);
      const values = states(site,side);
      select.title = ends.map((key,k) => key+" · "+labels[values[k]]+" "+(ports[key]?.detail||"")).join("\n");
      select.onchange = () => {
        for (const key of ends) ports[key] = {state:select.value};
        source = "Manuell bearbeitet";
        duration = "unbekannt";
        render();
      };
      cell.append(select,node("small",values[0]!==values[1] ? values.map(v=>labels[v]).join(" / ") : site[side].switch_port+" → "+site[side].core_port));
      row.append(cell);
    });
    const editButton = node("button","Bearbeiten");
    editButton.onclick = () => edit(i);
    const cell = node("td","");
    cell.append(editButton);
    row.append(cell);
    el("rows").append(row);
  });
  try { localStorage.setItem("faserblick-v1",JSON.stringify({inv,ports,source,duration})); } catch {}
}
function move(from,to) {
  if (to<0 || to>=inv.standorte.length || to===from) return;
  const [site] = inv.standorte.splice(from,1);
  inv.standorte.splice(to,0,site);
  if (!source.includes("neu geordnet")) source += " · neu geordnet";
  render();
  document.querySelector('[data-index="'+to+'"] .handle').focus();
}
function startDrag(event,from) {
  if (event.button!==0) return;
  const handle = event.currentTarget;
  handle.setPointerCapture(event.pointerId);
  const box = handle.parentElement;
  const route = el("route");
  const bounds = route.getBoundingClientRect();
  const boxes = [...document.querySelectorAll(".device[data-index]")];
  let to = from;
  const start = route.scrollLeft;
  let x = event.clientX;
  function update() {
    if (x<bounds.left+35) route.scrollLeft -= 10;
    if (x>bounds.right-35) route.scrollLeft += 10;
    box.style.transform = "translateX("+(x-event.clientX+route.scrollLeft-start)+"px)";
    const distances = boxes.map(b => Math.abs(b.offsetLeft+b.offsetWidth/2-x-route.scrollLeft));
    to=distances.indexOf(Math.min(...distances));
    boxes.forEach((b,i)=>b.classList.toggle("target",i===to && i!==from));
  }
  box.style.zIndex=2;
  handle.onpointermove = e => {x=e.clientX;update();};
  const timer = setInterval(update,40);
  handle.onlostpointercapture = () => {
    clearInterval(timer);
    box.style.transform="";
    box.style.zIndex="";
    boxes.forEach(b=>b.classList.remove("target"));
    handle.onpointermove=null;
    handle.onlostpointercapture=null;
    move(from,to);
  };
  handle.onpointercancel = () => {clearInterval(timer);to=from;};
}
function edit(i) {
  editing=i;
  const core = i===-1 || i===inv.standorte.length;
  const site = inv.standorte[i];
  el("heading").textContent = core?"Core bearbeiten":site?"Switch bearbeiten":"Switch hinzufügen";
  el("edit").reset();
  el("error").textContent="";
  el("remove").hidden = !site || inv.standorte.length===1;
  el("edit").elements.host.value = hosts(inv)[i+1]||"";
  el("edit").querySelectorAll("fieldset").forEach((field,j)=>{
    field.hidden=core;
    field.disabled=core;
    field.querySelector("legend").textContent=inv[sides[j]];
    const values=site?.[sides[j]];
    field.querySelectorAll("input")[0].value=values?.core_port||"";
    field.querySelectorAll("input")[1].value=values?.switch_port||"Te1/1/"+(j+1);
  });
  el("editor").showModal();
}
function applyInventory(next) {
  validate(next);
  const oldPairs = new Set(pairs().map(p=>JSON.stringify(p)));
  inv=next;
  const kept = pairs().filter(p=>oldPairs.has(JSON.stringify(p))).flat();
  ports=Object.fromEntries(Object.entries(ports).filter(([key])=>kept.includes(key)));
  source="Inventar bearbeitet";
  duration="unbekannt";
  el("editor").close();
  render();
}
el("edit").onsubmit = event => {
  event.preventDefault();
  const next=structuredClone(inv);
  const values=Object.fromEntries(new FormData(event.target));
  if (editing===-1) next.links=values.host;
  else if (editing===inv.standorte.length) next.rechts=values.host;
  else {
    const site={host:values.host,links:{core_port:values.lc,switch_port:values.ls},rechts:{core_port:values.rc,switch_port:values.rs}};
    if (editing===-2) next.standorte.push(site);
    else next.standorte[editing]=site;
  }
  try {applyInventory(next);} catch(err) {el("error").textContent=err.message;}
};
el("remove").onclick=()=>{
  const next=structuredClone(inv);
  next.standorte.splice(editing,1);
  applyInventory(next);
};
el("cancel").onclick=()=>el("editor").close();
el("add").onclick=()=>edit(-2);
el("clear").onclick=()=>{ports={};source="Manuelle Eingabe";duration="unbekannt";render();};
el("load").onclick=()=>el("file").click();
el("file").onchange=async event=>{
  const file=event.target.files[0];
  if (!file) return;
  try {
    const data=JSON.parse(await file.text());
    if (data.standorte) {
      validate(data);
      inv=data;
      ports={};
      duration="unbekannt";
      source="Inventar · "+file.name;
    } else {
      if (!data.ports || typeof data.ports!=="object" || Array.isArray(data.ports) ||
          JSON.stringify(data.reihenfolge)!==JSON.stringify(hosts(inv)) ||
          (data.portpaare && JSON.stringify(data.portpaare)!==JSON.stringify(pairs()))) throw Error("Lade zuerst das zur Messung passende Inventar mit derselben Reihenfolge.");
      const keys=new Set(pairs().flat());
      for (const [key,row] of Object.entries(data.ports)) {
        if (!keys.has(key) || typeof row?.state!=="string" || !Object.hasOwn(labels,row.state)) throw Error("Unbekannter Port oder Messwert: "+key);
      }
      ports=data.ports;
      duration=data.dauer_s??"unbekannt";
      source=(data.start||file.name)+(data.portpaare?"":" · Portpaare prüfen");
    }
    render();
  } catch(err) {alert("Import fehlgeschlagen. "+err.message);}
  event.target.value="";
};
function download(name,data) {
  const link=document.createElement("a");
  link.download=name+".json";
  link.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"}));
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
  el("exports").close();
}
el("save").onclick=()=>el("exports").showModal();
el("close").onclick=()=>el("exports").close();
el("inventory").onclick=()=>download("meine-trasse",inv);
el("snapshot").onclick=()=>download("messung",{start:source,dauer_s:duration,reihenfolge:hosts(inv),portpaare:pairs(),ports});
function demo() {
  inv={links:"CORE-L",rechts:"CORE-R",standorte:[]};
  ports={};
  for (let n=1;n<=3;n++) {
    const site={host:"SW-"+n};
    for (const [j,side] of sides.entries()) {
      site[side]={core_port:"Te1/1/"+n,switch_port:"Te1/1/"+(j+1)};
      for (const key of pair(site,side)) ports[key]={state:(n===1)===(j===0)?"up":"down"};
    }
    inv.standorte.push(site);
  }
  source="Beispielmessung";
  duration="unbekannt";
  render();
}
el("demo").onclick=()=>{if(confirm("Aktuelle Trasse durch das Beispiel ersetzen?")) demo();};
try {
  ({inv,ports,source,duration="unbekannt"}=JSON.parse(localStorage.getItem("faserblick-v1")));
  validate(inv);
  render();
} catch {demo();}
