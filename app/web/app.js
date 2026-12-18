{
// ---------- utilidades ----------
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const f1 = x => x == null ? "–" : (+x).toLocaleString("es-ES", {minimumFractionDigits: 1, maximumFractionDigits: 1});
const f0 = x => x == null ? "–" : Math.round(x).toLocaleString("es-ES");
const pDate = s => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
const fDate = (s, o = {day: "numeric", month: "long", year: "numeric"}) => pDate(s).toLocaleDateString("es-ES", o);
const MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];
const COL = {ecmwf_ifs025: "--c-ifs", ecmwf_aifs025_single: "--c-aifs", gfs_global: "--c-gfs", icon_global: "--c-icon",
  ukmo_global_deterministic_10km: "--c-ukmo", gem_global: "--c-gem", persistencia: "--c-per"};
const NICK = {ecmwf_ifs025: "el europeo", ecmwf_aifs025_single: "la IA europea", gfs_global: "el americano", icon_global: "el alemán",
  ukmo_global_deterministic_10km: "el británico", gem_global: "el canadiense"};
const col = id => `var(${COL[id] || "--c-per"})`;
const VARS = [{k: "tmax", n: "Máxima", ph: "la temperatura máxima", u: "°C"}, {k: "tmin", n: "Mínima", ph: "la temperatura mínima", u: "°C"},
  {k: "rain", n: "¿Lloverá?", ph: "si lloverá o no", u: "mm"}];
const VI = {tmax: 0, tmin: 1, rain: 2};
const S = {lead: 7, v: "tmax", scope: "all", city: "madrid", date: null, smodel: null, hm: "all", tcity: "madrid", tv: "0"};
let SUM, GEO, TODAY, MOD, MN = {}, PTS = {}, SER = {};

// ---------- carga con progreso ----------
async function getJSON(url, label) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + " " + r.status);
  const rd = r.body.getReader(); let n = 0; const parts = [];
  for (;;) { const {done, value} = await rd.read(); if (done) break; parts.push(value); n += value.length;
    if (label) $("#prog").textContent = `${label}: ${(n / 1024).toFixed(0)} KB`; }
  return JSON.parse(new TextDecoder().decode(await new Blob(parts).arrayBuffer()));
}
async function series(pid) {
  if (!SER[pid]) SER[pid] = await getJSON(`data/series/${pid}.json`);
  return SER[pid];
}

// ---------- puntuaciones ----------
const better = v => v === "rain" ? (a, b) => b - a : (a, b) => a - b;
const metric = (sc, v) => sc ? (v === "rain" ? sc.acc : sc.mae) : null;
function ranking(scope, L, v) {
  const t = SUM.scores[scope]?.[L]?.[v] || {};
  const rows = SUM.models.map(m => ({id: m.id, m, s: t[m.id], x: metric(t[m.id], v)}));
  const ok = rows.filter(r => r.x != null).sort((a, b) => better(v)(a.x, b.x));
  return {ok, off: rows.filter(r => r.x == null), per: t.persistencia ? {id: "persistencia", s: t.persistencia, x: metric(t.persistencia, v)} : null};
}
const scopeName = sc => sc === "all" ? "toda España" : (PTS[sc]?.name || sc);
const scopeIn = sc => sc === "all" ? "en España" : (PTS[sc] ? "en " + PTS[sc].name : "en la zona " + sc);
const leadTxt = L => L == 1 ? "1 día" : L + " días";

// ---------- controles ----------
function seg(el, items, key, after) {
  el.innerHTML = items.map(i => `<button type="button" id="${el.id}-${i.k}" data-k="${i.k}" aria-pressed="${String(S[key]) === String(i.k)}">${esc(i.n)}</button>`).join("");
  el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return;
    S[key] = key === "lead" ? +b.dataset.k : b.dataset.k;
    el.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x.dataset.k === b.dataset.k)); after(); });
}
function opts(sel, list, val) { sel.innerHTML = list.map(o => `<option value="${esc(o.v)}"${o.v === val ? " selected" : ""}>${esc(o.n)}</option>`).join(""); }

// ---------- carrera (portada) ----------
function renderRace() {
  const {ok, off, per} = ranking(S.scope, S.lead, S.v), v = S.v, V = VARS.find(x => x.k === v);
  const race = $("#race");
  if (!race.children.length) {
    race.innerHTML = [...SUM.models.map(m => m.id), "persistencia"].map(id => {
      const m = MN[id];
      return `<div class="lane${id === "persistencia" ? " per" : ""}" id="lane-${id}"><div class="nm"><b>${id === "persistencia" ? "Hará como hoy" : esc(m.name)}</b><span>${id === "persistencia" ? "la referencia más simple" : esc(NICK[id] + " · " + m.kind)}</span></div>
      <div class="track"><i style="width:0;background:${col(id)}"></i><em style="left:0">–</em></div></div>`; }).join("");
  }
  const all = [...ok.map(r => r.x), per?.x].filter(x => x != null);
  const lo = v === "rain" ? 50 : 0, hi = v === "rain" ? 100 : Math.max(...all) * 1.12;
  const set = (id, x, order, text, isOff) => {
    const lane = $("#lane-" + id); lane.style.order = order; lane.classList.toggle("off", !!isOff);
    const w = isOff ? 0 : Math.max(2, (x - lo) / (hi - lo) * 100);
    lane.querySelector("i").style.width = w + "%";
    const em = lane.querySelector("em"); em.textContent = text;
    em.style.left = (w > 55 ? 0 : w) + "%"; em.style.color = w > 55 ? "#fff" : "inherit";
  };
  ok.forEach((r, i) => set(r.id, r.x, i, (i < 3 ? ["1.º", "2.º", "3.º"][i] + "  " : "") + (v === "rain" ? f0(r.x) + " % de aciertos" : "falla " + f1(r.x) + " °C")));
  off.forEach((r, i) => set(r.id, 0, 20 + i, `sin archivo a ${leadTxt(S.lead)}`, true));
  if (per) set("persistencia", per.x, 10, v === "rain" ? f0(per.x) + " % de aciertos" : "falla " + f1(per.x) + " °C");
  const w = ok[0];
  $("#h1").textContent = w ? `A ${leadTxt(S.lead)} vista, ${w.m.name} es el que más acierta ${V.ph} ${scopeIn(S.scope)}` : "Sin datos para esta selección";
  $("#racenote").textContent = v === "rain"
    ? "Barra más larga = acierta más veces si llueve (al menos 1 mm) o no. La barra rayada es decir que mañana hará lo mismo que hoy."
    : "Barra más corta = se equivoca menos. Es el error medio de la temperatura, por arriba o por abajo. La barra rayada es decir que hará lo mismo que hoy.";
  if (!w) { $("#explain").textContent = ""; return; }
  const s = w.s, ex = $("#explain");
  if (v === "rain") {
    ex.innerHTML = `<p style="margin:0 0 .5em"><b>${esc(w.m.name)}</b> acierta si lloverá o no <b>${f0(s.acc)} de cada 100 días</b> cuando lo anuncia con ${leadTxt(S.lead)} de antelación.</p>
    <p style="margin:0">De los días que llovió, lo había avisado en el ${f0(s.pod)} %. Y de cada 10 veces que anunció lluvia, en ${f1(s.far / 10)} no cayó nada.${per ? ` Decir "hará como hoy" acierta el ${f0(per.x)} %.` : ""}</p>`;
  } else {
    const gain = per ? Math.round((1 - w.x / per.x) * 100) : null;
    ex.innerHTML = `<p style="margin:0 0 .5em">Si <b>${esc(w.m.name)}</b> anuncia <b>30 °C</b> con ${leadTxt(S.lead)} de antelación, lo normal es que acabe haciendo <b>entre ${f0(30 - w.x)} y ${f0(30 + w.x)} °C</b>.</p>
    <p style="margin:0">Clava ${V.ph} (menos de 2 °C de error) el <b>${f0(s.w2)} %</b> de los días.${gain != null ? ` Se equivoca un ${gain} % menos que decir "hará como hoy".` : ""}${Math.abs(s.bias) >= 0.5 ? ` Tiende a quedarse ${s.bias < 0 ? "corto (más frío)" : "largo (más calor)"} en ${f1(Math.abs(s.bias))} °C.` : ""}</p>`;
  }
}

// ---------- mapa ----------
const MAIN = {lon0: -9.6, lon1: 4.5, lat0: 35.85, lat1: 43.9, c: Math.cos(40 * Math.PI / 180)};
const CAN = {lon0: -18.3, lon1: -13.3, lat0: 27.55, lat1: 29.45, c: Math.cos(28.5 * Math.PI / 180)};
function renderMap() {
  const svg = $("#map"), W = svg.clientWidth || 700;
  const k = W / ((MAIN.lon1 - MAIN.lon0) * MAIN.c), H = (MAIN.lat1 - MAIN.lat0) * k;
  svg.setAttribute("height", H); svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pm = (lon, lat) => [(lon - MAIN.lon0) * MAIN.c * k, (MAIN.lat1 - lat) * k];
  const ks = k * 0.8, iw = (CAN.lon1 - CAN.lon0) * CAN.c * ks, ih = (CAN.lat1 - CAN.lat0) * ks, ix = W - iw - 6, iy = H - ih - 6;
  const pc = (lon, lat) => [ix + (lon - CAN.lon0) * CAN.c * ks, iy + (CAN.lat1 - lat) * ks];
  const path = (P, proj) => "M" + P.map(q => proj(q[0], q[1]).map(v => v.toFixed(1)).join(",")).join("L") + "Z";
  const land = proj => GEO.map(g => `<path d="${path(g.p, proj)}" fill="var(${g.c === "es" ? "--land" : "--land2"})" stroke="var(--coast)" stroke-width="${g.c === "es" ? 1 : .6}"/>`).join("");
  const {ok} = ranking("all", S.lead, S.v);
  let s = `<defs><clipPath id="cm"><rect width="${W}" height="${H}"/></clipPath><clipPath id="cc"><rect x="${ix}" y="${iy}" width="${iw}" height="${ih}"/></clipPath></defs>
  <rect width="${W}" height="${H}" fill="var(--sea)"/><g clip-path="url(#cm)">${land(pm)}</g>
  <rect x="${ix}" y="${iy}" width="${iw}" height="${ih}" fill="var(--sea)" stroke="var(--coast)"/><g clip-path="url(#cc)">${land(pc)}</g>
  <text x="${ix + 6}" y="${iy + 16}">Canarias</text>`;
  const r = Math.max(7, Math.min(11, W / 70));
  for (const p of SUM.points) {
    const [x, y] = p.lat < 30 ? pc(p.lon, p.lat) : pm(p.lon, p.lat);
    const rk = ranking(p.id, S.lead, S.v).ok, w = rk[0];
    const pos = {salamanca: "l", badajoz: "l", sevilla: "l", tenerife: "l", zaragoza: "l", navacerrada: "t", santander: "t"}[p.id] || "r";
    const left = pos === "l";
    s += `<g class="pt" tabindex="0" role="button" data-id="${esc(p.id)}" aria-label="${esc(p.name)}: gana ${esc(w ? w.m.name : "sin datos")}">
      <circle class="ring" cx="${x}" cy="${y}" r="${r + (p.id === S.city ? 4 : 0)}" fill="${w ? col(w.id) : "var(--c-per)"}" stroke="var(--bg)" stroke-width="2.5"/>
      ${W > 420 || p.id === S.city ? `<text class="city" x="${pos === "l" ? x - r - 4 : pos === "r" ? x + r + 4 : x}" y="${pos === "b" ? y + r + 14 : pos === "t" ? y - r - 5 : y + 4}" text-anchor="${pos === "l" ? "end" : pos === "r" ? "start" : "middle"}">${esc(p.name)}</text>` : ""}</g>`;
  }
  svg.innerHTML = s;
  // leyenda: cuántas ciudades gana cada modelo
  const wins = {}; SUM.points.forEach(p => { const w = ranking(p.id, S.lead, S.v).ok[0]; if (w) wins[w.id] = (wins[w.id] || 0) + 1; });
  $("#maplegend").innerHTML = SUM.models.filter(m => wins[m.id]).sort((a, b) => wins[b.id] - wins[a.id])
    .map(m => `<span class="chip"><i style="background:${col(m.id)}"></i>${esc(m.name)}: ${wins[m.id]} ${wins[m.id] == 1 ? "ciudad" : "ciudades"}</span>`).join("");
  const V = VARS.find(x => x.k === S.v);
  $("#maph").textContent = `El ganador en cada ciudad: ${V.n.toLowerCase().replace("¿", "").replace("?", "")} a ${leadTxt(S.lead)}`;
  renderCityCard();
}
function renderCityCard() {
  const p = PTS[S.city]; if (!p) return;
  const {ok, off, per} = ranking(p.id, S.lead, S.v), v = S.v;
  const hi = v === "rain" ? 100 : Math.max(...ok.map(r => r.x), per?.x || 0) * 1.12, lo = v === "rain" ? 50 : 0;
  const lane = (id, name, x) => `<div class="lane"><div class="nm"><b style="color:${col(id)}">${esc(name)}</b></div><div class="track"><i style="width:${Math.max(2, (x - lo) / (hi - lo) * 100)}%;background:${col(id)};opacity:.85"></i><em style="left:0;color:#fff">${v === "rain" ? f0(x) + " %" : f1(x) + " °C"}</em></div></div>`;
  $("#citycard").innerHTML = `<h3>${esc(p.name)}</h3><p class="small mute">${esc(p.zone)} · a ${leadTxt(S.lead)} · ${v === "rain" ? "% de aciertos lluvia sí/no" : "error medio de la " + (v === "tmax" ? "máxima" : "mínima")}</p>
    <div class="race mini" style="gap:6px">${ok.map(r => lane(r.id, r.m.name, r.x)).join("")}${per ? lane("persistencia", "Hará como hoy", per.x) : ""}</div>
    ${off.length ? `<p class="small mute" style="margin-top:8px">${off.map(r => esc(r.m.name)).join(" y ")}: sin archivo a ${leadTxt(S.lead)}.</p>` : ""}
    <button class="btn" type="button" id="b-tm" style="margin-top:10px">Ver ${esc(p.name)} en la máquina del tiempo</button>`;
}

// ---------- gráfico de líneas genérico ----------
function lines(svg, {xs, xl, series, y0, y1, yf, dash, labelsLeft}) {
  const W = svg.clientWidth || 600, H = +svg.getAttribute("height"), L = labelsLeft ? (W < 500 ? 84 : 104) : 44, R = labelsLeft ? 52 : (W < 500 ? 86 : 110), T = 14, B = 30;
  const x = i => L + (W - L - R) * i / Math.max(1, xs.length - 1), y = v => T + (H - T - B) * (1 - (v - y0) / (y1 - y0));
  const step = niceStep((y1 - y0) / 5);
  let s = "";
  for (let v = Math.ceil(y0 / step) * step; v <= y1 + 1e-9; v += step)
    s += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${labelsLeft ? W - R + 4 : L - 6}" y="${y(v) + 4}" text-anchor="${labelsLeft ? "start" : "end"}">${yf(v)}</text>`;
  xs.forEach((t, i) => { const lab = xl(t, i); if (lab) s += `<text x="${x(i)}" y="${H - 8}" text-anchor="middle">${esc(lab)}</text>`; });
  const labs = [];
  for (const se of series) {
    const pts = se.v.map((v, i) => v == null ? null : [x(i), y(v)]).filter(Boolean); if (!pts.length) continue;
    s += `<polyline fill="none" stroke="${se.c}" stroke-width="${se.w || 3}" ${se.dash ? 'stroke-dasharray="7 6"' : ""} stroke-linejoin="round" stroke-linecap="round" points="${pts.map(p => p.join(",")).join(" ")}"/>`;
    if (!se.nodots) pts.forEach(p => s += `<circle cx="${p[0]}" cy="${p[1]}" r="${se.r || 4.5}" fill="${se.c}"/>`);
    if (se.n) labs.push({y: (labelsLeft ? pts[0] : pts.at(-1))[1], x: (labelsLeft ? pts[0] : pts.at(-1))[0], n: se.n, c: se.c});
  }
  labs.sort((a, b) => a.y - b.y); for (let i = 1; i < labs.length; i++) if (labs[i].y - labs[i - 1].y < 16) labs[i].y = labs[i - 1].y + 16;
  labs.forEach(l => s += labelsLeft
    ? `<text class="lab" x="${L - 8}" y="${l.y + 5}" text-anchor="end" style="fill:${l.c}">${esc(l.n)}</text>`
    : `<text class="lab" x="${l.x + 8}" y="${l.y + 5}" style="fill:${l.c}">${esc(l.n)}</text>`);
  svg.innerHTML = s;
  return {x, y, W, H, L, R, T, B};
}
function niceStep(r) { const p = 10 ** Math.floor(Math.log10(r)), n = r / p; return (n < 1.5 ? 1 : n < 3 ? 2 : n < 7 ? 5 : 10) * p; }

// ---------- se desvanece ----------
function renderDecay() {
  const v = S.v, Ls = SUM.leads, svg = $("#decay");
  const ser = [...SUM.models.map(m => m.id), "persistencia"].map(id => ({
    n: id === "persistencia" ? "Hará como hoy" : MN[id].name, c: col(id), dash: id === "persistencia",
    v: Ls.map(L => metric(SUM.scores[S.scope]?.[L]?.[v]?.[id], v))}));
  const vals = ser.flatMap(s => s.v).filter(x => x != null);
  lines(svg, {xs: Ls, xl: L => leadTxt(L), series: ser, y0: Math.floor(Math.min(...vals) * 2) / 2 - (v === "rain" ? 2 : 0), y1: Math.ceil(Math.max(...vals) * 2) / 2,
    yf: x => v === "rain" ? f0(x) + " %" : f1(x) + "°"});
  const b1 = ranking(S.scope, Ls[0], v).ok[0], b7 = ranking(S.scope, Ls.at(-1), v).ok[0], p1 = SUM.scores[S.scope]?.[Ls[0]]?.[v]?.persistencia;
  if (!b1 || !b7) return;
  $("#decaystory").textContent = v === "rain"
    ? `${scopeIn(S.scope)[0].toUpperCase() + scopeIn(S.scope).slice(1)}, el mejor modelo acierta si lloverá el ${f0(b1.x)} % de los días a 1 día vista, pero solo el ${f0(b7.x)} % a ${leadTxt(Ls.at(-1))}.`
    : `${scopeIn(S.scope)[0].toUpperCase() + scopeIn(S.scope).slice(1)}, la mejor previsión de la ${v === "tmax" ? "máxima" : "mínima"} falla ${f1(b1.x)} °C a 1 día y ${f1(b7.x)} °C a ${leadTxt(Ls.at(-1))}. Decir "hará como hoy" ya falla ${f1(metric(p1, v))} °C a 1 día.`;
}

// ---------- máquina del tiempo ----------
const val = (arr, v) => arr == null ? null : arr[VI[v]];
async function renderTM() {
  const sr = await series(S.city), v = S.v, p = PTS[S.city], days = sr.days;
  const valid = days.map((d, i) => sr.obs[i] ? i : -1).filter(i => i >= 0);
  const inp = $("#in-date"); inp.min = days[valid[0]]; inp.max = days[valid.at(-1)];
  let i = days.indexOf(S.date);
  if (i < 0 || !sr.obs[i]) { i = hardest(sr, v, 7); S.date = days[i]; }
  inp.value = S.date;
  const o = val(sr.obs[i], v), Ls = [...SUM.leads].reverse();
  const ser = SUM.models.map(m => ({n: m.name, c: col(m.id), v: [...Ls.map(L => val(sr.fc[m.id]?.[L]?.[i], v)), null]}));
  const vals = [o, ...ser.flatMap(s => s.v)].filter(x => x != null);
  let y0 = Math.min(...vals), y1 = Math.max(...vals); if (v === "rain") { y0 = 0; y1 = Math.max(5, y1 * 1.1); } else { y0 = Math.floor(y0 - 1); y1 = Math.ceil(y1 + 1); }
  const g = lines($("#conv"), {xs: [...Ls, "obs"], xl: t => $("#conv").clientWidth < 560 ? (t === "obs" ? "Pasó" : t + " d") : t === "obs" ? "Lo que pasó" : t + (t == 1 ? " día antes" : " días antes"), series: ser, y0, y1,
    yf: x => v === "rain" ? f0(x) + " mm" : f0(x) + "°", labelsLeft: true});
  const svg = $("#conv"), xo = g.x(Ls.length), yo = g.y(o);
  svg.insertAdjacentHTML("beforeend", `<line x1="${g.L}" x2="${xo}" y1="${yo}" y2="${yo}" stroke="var(--ink)" stroke-width="2" stroke-dasharray="3 5"/>
    <circle cx="${xo}" cy="${yo}" r="11" fill="var(--ink)"/><text class="lab" x="${xo}" y="${yo - 18}" text-anchor="middle" style="fill:var(--ink);font-size:17px">${v === "rain" ? f1(o) + " mm" : f1(o) + " °C"}</text>`);
  // relato
  const at7 = SUM.models.map(m => ({m, x: val(sr.fc[m.id]?.[SUM.leads.at(-1)]?.[i], v)})).filter(r => r.x != null).sort((a, b) => Math.abs(a.x - o) - Math.abs(b.x - o));
  const fd = fDate(S.date, {weekday: "long", day: "numeric", month: "long", year: "numeric"}), u = v === "rain" ? " mm" : " °C";
  const what = v === "rain" ? (o >= 1 ? `llovieron ${f1(o)} mm` : "no llovió") : `la ${v === "tmax" ? "máxima" : "mínima"} fue de ${f1(o)} °C`;
  $("#tmstory").textContent = at7.length > 1
    ? `El ${fd}, en ${p.name} ${what}. Una semana antes, ${at7[0].m.name} era el que más se acercaba (${f1(at7[0].x)}${u}) y ${at7.at(-1).m.name} el que más se alejaba (${f1(at7.at(-1).x)}${u}).`
    : `El ${fd}, en ${p.name} ${what}.`;
  renderStrip(sr, i);
}
function hardest(sr, v, L) {
  let best = -1, bi = sr.days.length - 1;
  sr.days.forEach((d, i) => { const o = val(sr.obs[i], v); if (o == null) return;
    const xs = SUM.models.map(m => val(sr.fc[m.id]?.[L]?.[i], v)).filter(x => x != null); if (xs.length < 3) return;
    const sp = L === 7 ? Math.max(...xs) - Math.min(...xs) : Math.min(...xs.map(x => Math.abs(x - o)));
    if (sp > best) { best = sp; bi = i; } });
  return bi;
}
function renderStrip(sr, sel) {
  const svg = $("#strip"), W = svg.clientWidth || 700, H = +svg.getAttribute("height"), L = 40, R = 10, T = 10, B = 26, v = S.v;
  const m = S.smodel || ranking(S.city, S.lead, v).ok[0]?.id || SUM.models[0].id; S.smodel = m; $("#sel-smodel").value = m;
  const n = sr.days.length, x = i => L + (W - L - R) * i / (n - 1);
  const ob = sr.obs.map(a => val(a, v)), fc = (sr.fc[m]?.[S.lead] || []).map(a => val(a, v));
  let s = "";
  if (v === "rain") {
    const mx = Math.max(10, ...ob.filter(x => x != null), ...fc.filter(x => x != null)), mid = T + (H - T - B) / 2, k = (H - T - B) / 2 / mx, bw = Math.max(1, (W - L - R) / n);
    s += `<line x1="${L}" x2="${W - R}" y1="${mid}" y2="${mid}" stroke="var(--line)"/><text x="${L - 6}" y="${T + 12}" text-anchor="end">pasó</text><text x="${L - 6}" y="${H - B - 2}" text-anchor="end">dijo</text>`;
    ob.forEach((o, i) => { if (o >= 0.1) s += `<rect x="${x(i) - bw / 2}" y="${mid - o * k}" width="${bw}" height="${o * k}" fill="var(--ink)"/>`; });
    fc.forEach((f, i) => { if (f >= 0.1) s += `<rect x="${x(i) - bw / 2}" y="${mid}" width="${bw}" height="${f * k}" fill="${col(m)}"/>`; });
  } else {
    const vals = [...ob, ...fc].filter(x => x != null), y0 = Math.floor(Math.min(...vals) / 5) * 5, y1 = Math.ceil(Math.max(...vals) / 5) * 5;
    const y = t => T + (H - T - B) * (1 - (t - y0) / (y1 - y0));
    for (let t = y0; t <= y1; t += 10) s += `<line x1="${L}" x2="${W - R}" y1="${y(t)}" y2="${y(t)}" stroke="var(--line)"/><text x="${L - 6}" y="${y(t) + 4}" text-anchor="end">${t}°</text>`;
    const pl = (arr, c, w) => { let d = "", pen = false; arr.forEach((t, i) => { if (t == null) { pen = false; return; } d += (pen ? "L" : "M") + x(i).toFixed(1) + "," + y(t).toFixed(1); pen = true; });
      return `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round"/>`; };
    s += pl(fc, col(m), 1.6) + pl(ob, "var(--ink)", 1.6);
  }
  sr.days.forEach((d, i) => { if (d.endsWith("-01")) { const mo = +d.slice(5, 7); s += `<text x="${x(i)}" y="${H - 6}" text-anchor="middle">${MESES[mo - 1]}${mo === 1 ? " " + d.slice(2, 4) : ""}</text>`; } });
  s += `<line x1="${x(sel)}" x2="${x(sel)}" y1="${T}" y2="${H - B}" stroke="var(--acc)" stroke-width="2"/><rect x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}" fill="transparent" style="cursor:crosshair" id="striphit"/>`;
  svg.innerHTML = s;
  $("#striph").textContent = `Todo el periodo en ${PTS[S.city].name}`;
  $("#stripsub").innerHTML = v === "rain"
    ? `Arriba, en negro, la lluvia que cayó cada día; abajo, en color, la que anunció ${esc(MN[m].name)} ${leadTxt(S.lead)} antes. Pulsa en el gráfico para ir a ese día.`
    : `En negro, lo que pasó cada día; en color, lo que anunció ${esc(MN[m].name)} ${leadTxt(S.lead)} antes. Donde se separan, falló. Pulsa en el gráfico para ir a ese día.`;
  $("#striphit").onclick = e => { const r = svg.getBoundingClientRect(), i = Math.round((e.clientX - r.left - L) / (W - L - R) * (n - 1));
    if (sr.obs[i]) { S.date = sr.days[i]; renderTM(); } };
}

// ---------- mes a mes ----------
function heat(x, lo, hi, rev) {
  let t = Math.max(0, Math.min(1, (x - lo) / (hi - lo))); if (rev) t = 1 - t;
  const st = [[255, 244, 206], [250, 176, 82], [214, 64, 42], [128, 22, 30]];
  const j = Math.min(2, Math.floor(t * 3)), u = t * 3 - j, c = st[j].map((a, q) => Math.round(a + (st[j + 1][q] - a) * u));
  return [`rgb(${c})`, t > .45 ? "#fff" : "#1a1a1a"];
}
function renderHM() {
  const v = S.v === "rain" ? 1 : 0, t = SUM.monthly[S.hm]?.[S.lead] || {};
  const months = [...new Set(Object.values(t).flatMap(o => Object.keys(o)))].sort();
  const ids = [...SUM.models.map(m => m.id), "persistencia"].filter(id => t[id]);
  const all = ids.flatMap(id => months.map(mo => t[id][mo]?.[v])).filter(x => x != null);
  const lo = Math.min(...all), hi = Math.max(...all);
  const bestOf = mo => { const xs = ids.filter(id => id !== "persistencia" && t[id][mo]?.[v] != null); return xs.sort((a, b) => v ? t[b][mo][v] - t[a][mo][v] : t[a][mo][v] - t[b][mo][v])[0]; };
  const best = Object.fromEntries(months.map(mo => [mo, bestOf(mo)]));
  $("#hm").innerHTML = `<tr><th></th>${months.map(mo => `<th>${MESES[+mo.slice(5) - 1]}${mo.slice(5) === "01" || mo === months[0] ? "<br>" + mo.slice(0, 4) : ""}</th>`).join("")}</tr>` +
    ids.map(id => `<tr><td style="color:${col(id)}">${id === "persistencia" ? "Hará como hoy" : esc(MN[id].name)}</td>${months.map(mo => {
      const x = t[id][mo]?.[v]; if (x == null) return "<td></td>";
      const [bg, fg] = heat(x, lo, hi, v === 1);
      return `<td style="background:${bg};color:${fg};${best[mo] === id ? "box-shadow:inset 0 0 0 3px var(--ink)" : ""}" title="${esc(fDate(mo + "-01", {month: "long", year: "numeric"}))}">${v ? f0(x) : f1(x)}</td>`; }).join("")}</tr>`).join("");
  $("#hmsub").textContent = (v ? `Porcentaje de días en que acertó si llovería, a ${leadTxt(S.lead)}.` : `Error medio de la máxima (°C) a ${leadTxt(S.lead)}${S.v === "tmin" ? " (la mínima no se desglosa por meses)" : ""}.`) +
    " Más oscuro = peor. El recuadro marca al ganador de cada mes.";
}

// ---------- episodios ----------
function renderEvents() {
  const K = {lluvia: ["Lluvia intensa", "#1d6fd6", 2], calor: ["Calor extremo", "#d8401f", 0], "frío": ["Frío intenso", "#0d8fb3", 1], sorpresa: ["Sorpresa", "#7046c4", 0]};
  $("#events").innerHTML = SUM.events.map((e, n) => {
    const [kn, kc, vi] = K[e.kind], o = e.obs[vi], u = vi === 2 ? " mm" : " °C", Ls = [...SUM.leads].reverse();
    const cells = SUM.models.map(m => `<div class="m" style="color:${col(m.id)}">${esc(m.name)}</div>` + Ls.map(L => {
      const f = e.fc[m.id]?.[L]?.[vi]; if (f == null) return "<div></div>";
      const [bg, fg] = vi === 2 ? (f < 1 ? ["var(--line)", "var(--ink)"] : [`rgba(29,111,214,${(0.25 + 0.75 * Math.min(1, f / 30)).toFixed(2)})`, f >= 8 ? "#fff" : "var(--ink)"]) : heat(Math.abs(f - o), 0, 6);
      return `<div style="background:${bg};color:${fg}">${vi === 2 ? f0(f) : f0(f)}</div>`; }).join("")).join("");
    return `<button type="button" class="evc" id="ev-${n}" data-n="${n}"><span class="k" style="background:${kc}">${kn}</span>
      <h3>${esc(PTS[e.pid].name)}, ${esc(fDate(e.date))}</h3>
      <p style="margin:0 0 10px">${vi === 2 ? "Cayeron" : e.kind === "frío" ? "Mínima de" : "Máxima de"} <b class="big" style="font-size:30px">${f1(o)}${u}</b></p>
      <div class="rgrid" style="grid-template-columns:minmax(70px,1.4fr) repeat(${Ls.length},minmax(0,1fr))"><div class="h"></div>${Ls.map(L => `<div class="h">${L} d</div>`).join("")}${cells}</div>
      <p class="small mute" style="margin:8px 0 0">Lo que anunciaba cada modelo con 7, 5, 3 y 1 día de antelación${vi === 2 ? " (más azul = más lluvia anunciada)" : " (más oscuro = más lejos)"}.</p></button>`;
  }).join("");
}

// ---------- hoy ----------
function renderToday() {
  if (!TODAY || !TODAY.points[S.tcity]) { $("#todaysub").textContent = "Aún no hay previsión guardada."; return; }
  const P = TODAY.points[S.tcity], days = P.time, tv = +S.tv, sc = SUM.scores[S.tcity]?.["5"]?.[tv ? "tmin" : "tmax"] || {};
  $("#todayh").textContent = `Temperatura ${tv ? "mínima" : "máxima"} prevista (°C)`;
  const ids = SUM.models.map(m => m.id).filter(id => P[id] && P[id][0]?.some(x => x != null));
  const wts = Object.fromEntries(ids.map(id => [id, sc[id]?.mae ? 1 / sc[id].mae ** 2 : 0]));
  const cons = days.map((d, i) => { let a = 0, b = 0; ids.forEach(id => { const x = P[id][tv][i]; if (x != null && wts[id]) { a += x * wts[id]; b += wts[id]; } }); return b ? a / b : null; });
  const ser = [...ids.map(id => ({n: MN[id].name, c: col(id), w: 2.2, r: 3.5, v: P[id][tv]})), {n: "Consenso", c: "#fff", w: 5, r: 5, v: cons}];
  const vals = ser.flatMap(s => s.v).filter(x => x != null);
  const svg = $("#today");
  lines(svg, {xs: days, xl: (d, i) => (svg.clientWidth < 520 && i % 2) ? "" : fDate(d, {weekday: "short", day: "numeric"}), series: ser,
    y0: Math.floor(Math.min(...vals) - 1), y1: Math.ceil(Math.max(...vals) + 1), yf: x => f0(x) + "°"});
  svg.querySelectorAll("text").forEach(t => { if (!t.classList.contains("lab")) t.style.fill = "#cfe0fa"; });
  svg.querySelectorAll("line").forEach(l => l.setAttribute("stroke", "rgba(255,255,255,.18)"));
  const best = ranking(S.tcity, 5, tv ? "tmin" : "tmax").ok[0];
  $("#todaysub").textContent = `Previsión guardada el ${fDate(TODAY.date)}. La línea blanca gruesa es un consenso que da más peso a los modelos que mejor lo han hecho en ${PTS[S.tcity].name}${best ? ` (aquí el más fiable a 5 días es ${best.m.name})` : ""}. De los días 8 a 10 todavía no sabemos quién acierta: empezamos a guardarlos ahora.`;
  $("#train").style.gridTemplateColumns = `minmax(80px,1.3fr) repeat(${days.length},minmax(34px,1fr))`;
  $("#train").innerHTML = `<div class="h"></div>${days.map(d => `<div class="h" style="color:#cfe0fa">${esc(fDate(d, {weekday: "short", day: "numeric"}))}</div>`).join("")}` +
    ids.map(id => `<div class="m" style="color:#fff">${esc(MN[id].name)}</div>` + P[id][2].map(x => {
      if (x == null) return `<div style="background:rgba(255,255,255,.06)"></div>`;
      const a = Math.min(1, x / 15); return `<div style="background:rgba(120,200,255,${x >= 0.5 ? .25 + a * .75 : .08});color:#fff">${x >= 0.5 ? f0(x) : "·"}</div>`; }).join("")).join("");
}

// ---------- textos fijos con datos ----------
function renderStatic() {
  const [a, b] = SUM.period;
  $("#sub").textContent = `Comparamos lo que anunció cada modelo con lo que pasó de verdad en ${SUM.points.length} ciudades, del ${fDate(a)} al ${fDate(b)}. Elige con cuánta antelación, qué variable y dónde.`;
  const H = [
    ["¿Qué es un modelo?", "Un programa que simula la atmósfera en superordenadores, desde el estado actual hacia el futuro. Cada país grande tiene el suyo; el ECMWF tiene además uno de inteligencia artificial (AIFS), que ha aprendido de 40 años de tiempo pasado."],
    ["¿Qué es la antelación?", "Los días que pasan entre que se hace la previsión y el día previsto. Una previsión a 7 días para el sábado es la que salió el sábado anterior. Cuanto más lejos, más se desvanece."],
    ["¿Contra qué comparamos?", "Contra ERA5, una reconstrucción muy precisa del tiempo que hizo, hora a hora y en toda Europa. Es lo más parecido a una medida objetiva mientras no conectemos las estaciones de AEMET."],
    ["La malla", "Los modelos dividen el mundo en cuadrados de 10 a 25 km de lado. Para cada ciudad tomamos el cuadrado más cercano; en la costa o en la montaña ese cuadrado puede mezclar mar y tierra o alturas distintas."],
    ["Hará como hoy", "La referencia más simple: decir que dentro de X días hará lo mismo que hoy. Si un modelo no la mejora claramente, a ese plazo no aporta. Sirve para dar valor a las cifras."],
    ["¿Qué cuenta como lluvia?", "Un día es de lluvia si caen al menos 1 mm. Medimos si el modelo acertó el sí o el no, cuántos días de lluvia avisó y cuántas falsas alarmas dio."]];
  $("#howto").innerHTML = H.map(h => `<div class="card"><h3>${esc(h[0])}</h3><p style="margin:0">${esc(h[1])}</p></div>`).join("");
  $("#caveat").innerHTML = `<b>Ojo con el resultado.</b> ERA5 lo produce el propio ECMWF con su modelo, y la AIFS se entrenó para imitarlo, así que esta comparación les da algo de ventaja. El veredicto definitivo llegará al medir contra las estaciones de AEMET.`;
  $("#foot").innerHTML = `<p>Datos: previsiones pasadas de <a href="https://open-meteo.com/en/docs/previous-runs-api">Open-Meteo</a> (ECMWF, NOAA, DWD, Met Office, ECCC) y reanálisis <a href="https://cds.climate.copernicus.eu/">ERA5 de Copernicus</a>. Mapa: Natural Earth. Actualizado el ${esc(fDate(SUM.generated))}. Día natural en hora local; mismos días para todos los modelos en cada comparación.</p>`;
}

function renderAll() { renderRace(); renderMap(); renderDecay(); renderHM(); renderTM(); }

// ---------- arranque ----------
async function start() {
  try {
    SUM = await getJSON("data/summary.json", "Resultados");
    GEO = await getJSON("data/geo.json", "Mapa");
    try { TODAY = await getJSON("data/today.json", "Previsión de hoy"); } catch (e) { TODAY = null; }
  } catch (e) { $("#loading").textContent = "No se pudieron cargar los datos (" + e.message + ")."; return; }
  SUM.models.forEach(m => MN[m.id] = m); SUM.points.forEach(p => PTS[p.id] = p);
  MOD = SUM.models;
  seg($("#seg-lead"), SUM.leads.map(L => ({k: L, n: leadTxt(L)})), "lead", renderAll);
  seg($("#seg-var"), VARS, "v", renderAll);
  seg($("#seg-tv"), [{k: "0", n: "Máxima"}, {k: "1", n: "Mínima"}], "tv", renderToday);
  const zones = [{v: "all", n: "Toda España"}, ...SUM.zones.map(z => ({v: z, n: "Zona: " + z})), ...SUM.points.map(p => ({v: p.id, n: p.name}))];
  opts($("#sel-scope"), zones, S.scope);
  $("#sel-scope").onchange = e => { S.scope = e.target.value; if (PTS[S.scope]) S.city = S.scope; renderAll(); };
  const cities = SUM.points.map(p => ({v: p.id, n: p.name})).sort((a, b) => a.n.localeCompare(b.n, "es"));
  opts($("#sel-city"), cities, S.city); opts($("#sel-tcity"), cities, S.tcity);
  opts($("#sel-hm"), [{v: "all", n: "Toda España"}, ...cities], S.hm);
  opts($("#sel-smodel"), SUM.models.map(m => ({v: m.id, n: m.name})), null);
  $("#sel-city").onchange = e => { S.city = e.target.value; S.date = null; S.smodel = null; renderMap(); renderTM(); };
  $("#sel-tcity").onchange = e => { S.tcity = e.target.value; renderToday(); };
  $("#sel-hm").onchange = e => { S.hm = e.target.value; renderHM(); };
  $("#sel-smodel").onchange = e => { S.smodel = e.target.value; renderTM(); };
  $("#in-date").onchange = e => { if (e.target.value) { S.date = e.target.value; renderTM(); } };
  $("#b-rand").onclick = async () => { const sr = await series(S.city), ok = sr.days.filter((d, i) => sr.obs[i]); S.date = ok[Math.floor(Math.random() * ok.length)]; renderTM(); };
  $("#b-hard").onclick = async () => { const sr = await series(S.city); S.date = sr.days[hardest(sr, S.v, 3)]; renderTM(); };
  const pick = id => { S.city = id; S.date = null; S.smodel = null; $("#sel-city").value = id; renderMap(); renderTM(); };
  $("#map").addEventListener("click", e => { const g = e.target.closest(".pt"); if (g) pick(g.dataset.id); });
  $("#map").addEventListener("keydown", e => { const g = e.target.closest(".pt"); if (g && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); pick(g.dataset.id); } });
  $("#citycard").addEventListener("click", e => { if (e.target.id === "b-tm") { $("#maquina").scrollIntoView({behavior: "smooth"}); } });
  $("#events").addEventListener("click", e => { const b = e.target.closest(".evc"); if (!b) return; const ev = SUM.events[+b.dataset.n];
    S.city = ev.pid; S.date = ev.date; S.smodel = null; S.v = ev.kind === "lluvia" ? "rain" : ev.kind === "frío" ? "tmin" : "tmax";
    $("#sel-city").value = ev.pid; document.querySelectorAll("#seg-var button").forEach(x => x.setAttribute("aria-pressed", x.dataset.k === S.v));
    renderAll(); $("#maquina").scrollIntoView({behavior: "smooth"}); });
  $("#loading").hidden = true; $("#app").hidden = false;
  renderStatic(); renderEvents(); renderAll(); renderToday();
  let raf = 0; const ro = new ResizeObserver(() => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => { renderMap(); renderDecay(); renderTM(); renderToday(); }); });
  [$("#map"), $("#decay"), $("#conv")].forEach(el => ro.observe(el));
}
start();
}
