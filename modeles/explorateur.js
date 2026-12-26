// Dessinateur unique de l'explorateur (rejeu.html) et du rapport. D : données, VUES : catalogue des vues.
const X = 105, Y = 68, EQ = ["nous", "adverse"], $ = (s, r = document) => r.querySelector(s), esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const nf = (v, d = 1) => v == null ? "" : (Math.abs(v) < 5e-5 ? 0 : Number(v)).toLocaleString("fr-FR", { maximumFractionDigits: Math.abs(v) < .1 ? Math.max(d, 4) : Math.abs(v) < 1 ? Math.max(d, 2) : d });
const mmss = t => `${String(Math.floor(t / 60)).padStart(2, "0")}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
const CAT = ["#2a78d6", "#c8372d", "#1f8a5b", "#b26a00", "#7a4fc9", "#0f8a9d", "#b0457f", "#5c6675"];
const etat = { v: "terrain_2d_interactif", e: "", j: "", a: 0, b: 1e9, m: "" };
const vide = m => `<div class=vide>${m}</div>`;
const tip = s => ` data-tip="${esc(s)}"`;
const clair = (c, q) => { const n = [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); return `rgb(${n.map(v => Math.round(255 + (v - 255) * q)).join()})`; };
const texte = (x, y, s, o = "") => `<text x="${x}" y="${y}" font-size="2.4" fill="#1b2330" ${o}>${esc(s)}</text>`;

function terrain(corps, fond = "") {
  const l = 'fill="none" stroke="#9aa4b1" stroke-width=".25"';
  return `<svg viewBox="-2 -2 109 72" role="img"><rect x="-2" y="-2" width="109" height="72" fill="#fbfcfd"/>${fond}<g ${l}><rect width="105" height="68"/><path d="M52.5 0V68M0 13.84H16.5V54.16H0M105 13.84H88.5V54.16H105M0 24.84H5.5V43.16H0M105 24.84H99.5V43.16H105"/><circle cx="52.5" cy="34" r="9.15"/></g>${corps}</svg>`;
}
const filtre = (e, j) => D.E.filter(x => x.e === e && (!j || x.j === j) && x.t >= etat.a && x.t <= etat.b);
const a_tout = (x, f) => f.split(" ").every(c => x.f.includes(c));
const nomj = (e, j) => { const q = D.joueurs.find(p => p[0] === e && p[1] === j); return j ? (D.qui || {})[`${e}:${j}`] ? `${D.qui[`${e}:${j}`]} (${j})` : `${/^\d+$/.test(j) ? "n° " : ""}${j}${q && q[2] ? " (" + q[2] + ")" : ""}` : ""; };
const bulleE = x => `${mmss(x.t)} ${nomj(x.e, x.j)}${x.d ? " › " + x.d : ""}${x.genre ? " · " + x.genre : ""}${x.xt != null ? " · xT " + nf(x.xt, 3) : ""}${x.xp != null ? " · xPass " + Math.round(100 * x.xp) + " %" : ""}${x.xg != null ? " · xG " + nf(x.xg, 2) : ""}${x.pack != null ? " · " + x.pack + " éliminés" : ""}`;

function fleche(x, c, w) {
  const [a, b] = [x.a, x.b], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], t = .8 + w;
  const rate = x.f.some(q => ["passe", "centre", "dribble"].includes(q)) && !x.f.includes("reussi");
  const f = [b[0] - u[0] * t, b[1] - u[1] * t];
  return `<g${tip(bulleE(x))}><line x1="${a[0]}" y1="${a[1]}" x2="${f[0]}" y2="${f[1]}" stroke="${c}" stroke-width="${w}" ${rate ? 'stroke-dasharray="1.2 .9"' : ""}/><path d="M${b[0]} ${b[1]}L${f[0] - u[1] * t * .5} ${f[1] + u[0] * t * .5}L${f[0] + u[1] * t * .5} ${f[1] - u[0] * t * .5}Z" fill="${c}"/><line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="transparent" stroke-width="2.4"/></g>`;
}
const legende = L => `<div class=leg>${L.map(([c, n]) => `<span><i style="background:${c}"></i>${esc(n)}</span>`).join("")}</div>`;

const T = {
  actions(v, e, j) {
    const L = filtre(e, j).filter(x => x.b && a_tout(x, v.f)); if (!L.length) return vide("Aucune action de ce type dans ce filtre.");
    let leg = "", c = () => D.coul[e], w = () => .4;
    if (v.w) { const m = Math.max(...L.map(x => x[v.w] || 0), 1e-9); w = x => .25 + 1.1 * Math.max(0, x[v.w] || 0) / m; leg = `<p>Épaisseur : ${v.w === "xt" ? "menace gagnée" : "adversaires éliminés"}, maximum ${nf(m, 3)}.</p>`; }
    if (v.c === "genre") { const g = [...new Set(L.map(x => x.genre))].sort(); c = x => CAT[g.indexOf(x.genre) % 8]; leg = legende(g.map((q, i) => [CAT[i % 8], `${q} (${L.filter(x => x.genre === q).length})`])); }
    if (v.c === "xp") { const s = [["#0b3f7f", 0, .7, "moins de 70 %"], ["#4a8ad4", .7, .9, "70 à 90 %"], ["#a9c4e6", .9, 2, "plus de 90 %"]]; c = x => (s.find(q => (x.xp ?? 1) < q[2]) || s[2])[0]; leg = legende(s.map(q => [q[0], "réussite attendue : " + q[3]])); }
    if (v.c === "vaep") { c = x => x.vaep == null ? "#9aa4b1" : x.vaep > .002 ? "#1f6fb2" : x.vaep < -.002 ? "#b8442a" : "#9aa4b1"; leg = legende([["#1f6fb2", "valeur positive"], ["#9aa4b1", "neutre"], ["#b8442a", "valeur négative"]]); }
    return `<p>${L.length} action${L.length > 1 ? "s" : ""}${L.some(x => x.f.some(q => q === "passe" || q === "centre") && !x.f.includes("reussi")) ? ", pointillés : ratée" : ""}</p>${leg}` + terrain(L.map(x => fleche(x, c(x), w(x))).join(""));
  },
  points(v, e, j) {
    const L = filtre(e, j).filter(x => a_tout(x, v.f)); if (!L.length) return vide("Aucune action de ce type dans ce filtre.");
    if (v.temps) return frise(L.map(x => [x.t, x.t + 2, bulleE(x)]), D.coul[e]);
    return `<p>${L.length} action${L.length > 1 ? "s" : ""}. Rempli : réussie ou but, vide : autre issue.</p>` + terrain(L.map(x => { const p = v.fin && x.b ? x.b : x.a, r = v.r ? .8 + 4 * Math.sqrt(x[v.r] || 0) : 1; return `<circle cx="${p[0]}" cy="${p[1]}" r="${r}" fill="${x.f.includes("reussi") || x.f.includes("but") || !["tir", "passe", "dribble", "pression"].some(q => x.f.includes(q)) ? D.coul[e] : "#fff"}" fill-opacity=".8" stroke="${D.coul[e]}" stroke-width=".35"${tip(bulleE(x))}/>`; }).join(""));
  },
  chaleur(v, e, j) {
    let P = [];
    if (v.src === "ev") P = filtre(e, j).filter(x => a_tout(x, v.f)).map(x => [...x.a, v.p ? Math.max(0, x[v.p] || 0) : 1]);
    else if (v.src === "reste" || v.src === "entre") P = ((v.src === "reste" ? D.R : D.N)[e] || []).filter(q => (!j || q[0] === j) && q[3] >= etat.a && q[3] <= etat.b).map(q => [q[1], q[2], 1]);
    else D.J[e].forEach(n => { if (j && n !== j) return; const c = `${e}:${n}`; D.pos[c].forEach((p, i) => { if (!p || D.t[i] < etat.a || D.t[i] > etat.b) return; const ph = D.poss[i] === (e === "nous" ? 1 : 2) ? "avec" : D.poss[i] ? "sans" : ""; if (v.ph && v.ph !== ph) return; if (v.src === "rapide" && !(D.vit[c][i] >= 19.8)) return; let x = p[0] / 10, y = p[1] / 10; if (e === "adverse") { x = X - x; y = Y - y; } if (v.surface && !(x > 88.5 && y > 13.84 && y < 54.16)) return; P.push([x, y, 1]); }); });
    if (!P.length || !P.some(p => p[2])) return vide("Aucune donnée dans ce filtre.");
    const nx = 42, ny = 27, g = new Float64Array(nx * ny), s = v.src === "ev" ? 5 : 3.2, h = Math.ceil(2.5 * s / 2.5);
    P.forEach(([x, y, w]) => { const a = Math.floor(x / 2.5), b = Math.floor(y / 2.52); for (let k = Math.max(0, a - h); k <= Math.min(nx - 1, a + h); k++) for (let l = Math.max(0, b - h); l <= Math.min(ny - 1, b + h); l++) g[l * nx + k] += w * Math.exp(-(((k + .5) * 2.5 - x) ** 2 + ((l + .5) * 2.52 - y) ** 2) / (2 * s * s)); });
    const m = Math.max(...g);
    return `<p>${v.src === "ev" ? P.length + " actions" : "Plus foncé : plus de temps passé"}. Échelle propre à cette carte.</p>` + terrain("", grille([...g], nx, ny, q => q / m, D.coul[e]));
  },
  grille(v, e) {
    const g = v.g === "xt" ? D.G.xt : (D.G[v.g] || {})[e]; if (!g || !g.length) return vide("Il manque les positions des deux équipes.");
    const M = Math.max(...g), m = v.g === "controle" || v.g === "vulnerable" ? 0 : Math.min(...g), Z = v.g === "controle" || v.g === "vulnerable" ? 100 : M;
    const t = { xt: "Probabilité que le ballon à cet endroit mène à un but", controle: "Part de contrôle moyenne, de 0 à 100 %", libre: "Distance moyenne au plus proche adversaire, en mètres", vulnerable: "Contrôle adverse quand il a le ballon, de 0 à 100 %. But défendu à gauche" }[v.g];
    return `<p>${t}.</p>` + terrain("", grille(g, 35, 22, q => (q - m) / (Z - m || 1), v.g === "xt" ? "#5b3f9e" : D.coul[e], q => nf(q, v.g === "xt" ? 3 : 1)));
  },
  zones(v, e) {
    const g = D.G.sup && D.G.sup[e]; if (!g) return vide("Il manque les positions des deux équipes.");
    const c = [0, 13.84, 24.84, 43.16, 54.16, 68]; let s = "";
    g.forEach((r, a) => r.forEach((q, b) => { const t = Math.min(1, Math.abs(q) / 2); s += `<rect x="${a * 35}" y="${c[b]}" width="35" height="${c[b + 1] - c[b]}" fill="${clair(q >= 0 ? "#1f6fb2" : "#b8442a", .75 * t)}" stroke="#fff" stroke-width=".3"/>` + texte(a * 35 + 17.5, (c[b] + c[b + 1]) / 2 + 1, (q > 0 ? "+" : "") + nf(q, 1), 'text-anchor="middle" font-weight="600" font-size="3"'); }));
    return `<p>Joueurs en plus (bleu) ou en moins (rouge) par zone, moyenne sur l'extrait, gardiens non comptés.</p>` + terrain(s);
  },
  flux(v, e, j) {
    const c = [0, 13.84, 24.84, 43.16, 54.16, 68.1], z = p => [Math.min(2, Math.floor(p[0] / 35)), c.findIndex((q, i) => p[1] < c[i + 1])], N = {};
    filtre(e, j).filter(x => x.b && a_tout(x, "passe reussi")).forEach(x => { const k = JSON.stringify([z(x.a), z(x.b)]); N[k] = (N[k] || 0) + 1; });
    const K = Object.entries(N); if (!K.length) return vide("Aucune passe réussie dans ce filtre.");
    const m = Math.max(...K.map(k => k[1])), p = q => [q[0] * 35 + 17.5, (c[q[1]] + Math.min(68, c[q[1] + 1])) / 2]; let s = "";
    K.sort((a, b) => a[1] - b[1]).forEach(([k, n]) => { const [a, b] = JSON.parse(k), A = p(a), B = p(b); if (a + "" === b + "") s += `<circle cx="${A[0]}" cy="${A[1]}" r="${1 + 2.5 * n / m}" fill="${clair(D.coul[e], .35)}" stroke="${D.coul[e]}" stroke-width=".3"${tip(n + " passes dans la zone")}/>` + texte(A[0], A[1] + .9, n, 'text-anchor="middle"'); else { const o = [(B[1] - A[1]), -(B[0] - A[0])], L = Math.hypot(...o), d = 2.2; s += fleche({ a: [A[0] + o[0] / L * d, A[1] + o[1] / L * d], b: [B[0] + o[0] / L * d, B[1] + o[1] / L * d], f: ["reussi"], t: 0, e, j: "" }, D.coul[e], .25 + 1.3 * n / m).replace(/data-tip="[^"]*"/, `data-tip="${n} passes"`); } });
    return `<p>Épaisseur : nombre de passes réussies d'une zone à l'autre, maximum ${m}.</p>` + terrain(s);
  },
  temps(v, e, j) {
    const S = {}, cle = v.s[0], def = D.S[cle], E = v.joueurs || (etat.e ? [etat.e] : EQ);
    const parJ = { ecart: D.ecart, vitesse: D.vit };
    (e ? [e] : E).forEach(q => {
      if (parJ[cle]) { if (j && parJ[cle][`${q}:${j}`]) S[q] = parJ[cle][`${q}:${j}`].map((y, i) => [D.t[i], y]); }
      else if (cle === "hauteur") { if (j && D.pos[`${q}:${j}`]) S[q] = D.pos[`${q}:${j}`].map((p, i) => [D.t[i], p ? (q === "nous" ? p[0] / 10 : X - p[0] / 10) : null]); }
      else if (def && def.ev) { let n = 0; const L = D.E.filter(x => x.e === q && (!j || x.j === j) && a_tout(x, def.ev + (def.et ? " " + def.et : "")) && (!def.p || x[def.p] != null)); if (L.length) S[q] = [[D.t[0] ?? L[0].t, 0], ...L.map(x => [x.t, n += def.p ? x[def.p] : 1])]; }
      else if (def && def[q]) S[q] = def[q].filter(p => !j || p[2] == null || p[2] === j).map(p => [p[0], p[1]]);
    });
    for (const q in S) S[q] = S[q].filter(p => p[0] >= etat.a && p[0] <= etat.b);
    if (!Object.values(S).some(s => s.filter(p => p[1] != null).length > 1)) return vide(["ecart", "vitesse", "hauteur"].includes(cle) && !j ? "Choisir un joueur." : cle.startsWith("rolling") || cle === "momentum" ? "Extrait trop court : une fenêtre glissante demande au moins 4 minutes codées sans coupure." : "Aucune donnée dans ce filtre.");
    return courbe(S, v.zero, v.moments, def && def.ev);
  },
  bandes(v, e) {
    const c = { nous: D.coul.nous, adverse: D.coul.adverse, aucune: "#c5ccd5" }, B = D.bandes;
    if (v.s === "possessions") return B.possessions.length ? legende([[c.nous, D.eq.nous], [c.adverse, D.eq.adverse], [c.aucune, "aucune"]]) + frise(B.possessions.map(p => [p[0], p[1], `${mmss(p[0])} à ${mmss(p[1])} ${D.eq[p[2]] || "aucune"}`, c[p[2]]])) : vide("Possessions non codées.");
    if (v.s === "score") return B.score.length ? frise(B.score.map(p => [p[0], p[1], p[2], { mène: "#1f6fb2", mené: "#b8442a" }[p[2]] || "#9aa4b1", p[2]])) : vide("Aucun but codé et aucun score de départ dans moments.csv.");
    const s = B.systeme[e]; if (!s || !s.length) return vide("Il manque les positions d'au moins 8 joueurs.");
    const n = {}; s.forEach(p => n[p[1]] = (n[p[1]] || 0) + 1); const o = Object.entries(n).sort((a, b) => b[1] - a[1]), t = o.slice(0, 6).map(q => q[0]), col = q => t.includes(q) ? CAT[t.indexOf(q)] : "#c5ccd5";
    return legende([...t.map(q => [col(q), `${q} : ${Math.round(100 * n[q] / s.length)} %`]), ...(o.length > 6 ? [["#c5ccd5", "autres"]] : [])]) + frise(s.map((p, i) => [p[0], (s[i + 1] || [p[0] + .5])[0], `${mmss(p[0])} ${p[1]}`, col(p[1])]));
  },
  barres(v, e, j) {
    let L = [], b = v.b === "*" ? etat.m || "total_passes" : v.b, u = "";
    const E = e ? [e] : EQ;
    if (b === "recup") E.forEach(q => (D.recup[q] || []).forEach(r => L.push([mmss(r[0]), r[1], q])));
    else if (b === "longueurs") E.forEach(q => { const P = filtre(q, j).filter(x => x.b && x.f.includes("passe")).map(x => Math.hypot(x.b[0] - x.a[0], x.b[1] - x.a[1])); [[0, 10], [10, 15], [15, 20], [20, 25], [25, 35], [35, 200]].forEach(([a, c]) => P.length && L.push([c > 100 ? "35 m et plus" : `${a} à ${c} m`, P.filter(d => d >= a && d < c).length, q])); });
    else if (b === "zones_vitesse") [1, 2, 3, 4, 5].forEach(z => E.forEach(q => { const M = D.M["zone_" + z] || {}, K = Object.keys(M).filter(k => k.startsWith(q + ":") && (!j || k === `${q}:${j}`)); if (K.length) L.push([["0 à 7", "7 à 14", "14 à 19,8", "19,8 à 25,2", "25,2 et plus"][z - 1] + " km/h", K.reduce((s, k) => s + M[k], 0), q]); }));
    else if (b === "phases") E.forEach(q => [["in_possession_distance", "avec ballon"], ["out_of_possession_distance", "sans ballon"]].forEach(([k, n]) => Object.entries(D.M[k] || {}).forEach(([c, y]) => c.startsWith(q + ":") && (!j || c === `${q}:${j}`) && L.push([`${c.split(":")[1]} ${n}`, y, q]))));
    else if (b === "vitesse_phase") E.forEach(q => D.J[q].forEach(n => { if (j && n !== j) return; const c = `${q}:${n}`; [[q === "nous" ? 1 : 2, "avec"], [q === "nous" ? 2 : 1, "sans"]].forEach(([p, t]) => { const w = D.vit[c].filter((s, i) => s != null && D.poss[i] === p); if (w.length > 25) L.push([`${n} ${t}`, w.reduce((a, s) => a + s, 0) / w.length, q]); }); }));
    else E.forEach(q => Object.entries(D.M[b] || {}).forEach(([c, y]) => c.startsWith(q + ":") && L.push([c.split(":")[1], y, q])));
    if (!L.length) return vide("Mesure indisponible dans cet extrait.");
    if (!["recup", "longueurs", "zones_vitesse", "phases", "vitesse_phase"].includes(b)) L.sort((a, c) => c[1] - a[1]);
    const M = Math.max(...L.map(l => Math.abs(l[1])), 1e-9), neg = L.some(l => l[1] < 0), x0 = neg ? 60 : 26, W = neg ? 34 : 62, h = 4.4;
    return `<svg viewBox="0 0 100 ${L.length * h + 2}" role="img">` + L.map((l, i) => { const w = Math.abs(l[1]) / M * W, y = i * h + 1; return `<g opacity="${j && l[0] !== j && L.some(q => q[0] === j) ? .45 : 1}"${tip(`${D.eq[l[2]]} ${l[0]} : ${nf(l[1])}`)}><text x="${neg ? 24 : 24.5}" y="${y + 2.5}" font-size="2.2" text-anchor="end" fill="#1b2330">${esc(l[0])}</text><rect x="${l[1] < 0 ? x0 - w : x0}" y="${y}" width="${w}" height="${h - 1.1}" rx=".5" fill="${D.coul[l[2]]}"/><text x="${l[1] < 0 ? x0 - w - .6 : x0 + w + .8}" y="${y + 2.5}" font-size="2.1" fill="#1b2330" text-anchor="${l[1] < 0 ? "end" : "start"}">${nf(l[1])}</text></g>`; }).join("") + "</svg>" + (e ? "" : legende(EQ.map(q => [D.coul[q], D.eq[q]])));
  },
  matrice(v, e, j) {
    const P = filtre(e, "").filter(x => x.b && a_tout(x, "passe reussi")); if (!P.length) return vide("Aucune passe réussie dans ce filtre.");
    const c = [13.84, 24.84, 43.16, 54.16, 99], zn = p => ["Déf", "Mil", "Off"][Math.min(2, Math.floor(p[0] / 35))] + " " + ["AG", "DG", "Axe", "DD", "AD"][c.findIndex(q => p[1] < q)];
    const f = v.m === "zones" ? x => [zn(x.a), zn(x.b)] : x => [x.j, x.d], N = {}, K = new Set; P.forEach(x => { const [a, b] = f(x); if (!b) return; N[a + "|" + b] = (N[a + "|" + b] || 0) + 1; K.add(a); K.add(b); });
    const O = v.m === "zones" ? ["Déf", "Mil", "Off"].flatMap(a => ["AG", "DG", "Axe", "DD", "AD"].map(b => a + " " + b)).filter(k => K.has(k)) : [...K].sort((a, b) => (isNaN(a) - isNaN(b)) || a - b || (a < b ? -1 : 1)), m = Math.max(...Object.values(N)), n = O.length, s = 76 / n;
    return `<p>Ligne : départ. Colonne : arrivée.${v.m === "zones" ? " AG, DG, Axe, DD, AD : aile gauche, demi-espace gauche, axe, demi-espace droit, aile droite." : ""}</p><svg viewBox="0 0 100 ${n * s + 14}" role="img">` + O.map((a, i) => `<text x="20" y="${12 + i * s + s / 2 + .8}" font-size="2.2" text-anchor="end">${esc(a)}</text><text transform="translate(${22 + i * s + s / 2} 11) rotate(-45)" font-size="2.2">${esc(a)}</text>` + O.map((b, k) => { const q = N[a + "|" + b] || 0; return `<rect x="${22 + k * s}" y="${12 + i * s}" width="${s - .3}" height="${s - .3}" fill="${q ? clair(D.coul[e], .15 + .75 * q / m) : "#f1f3f5"}"${tip(`${a} › ${b} : ${q}`)}/>` + (q ? `<text x="${22 + k * s + s / 2}" y="${12 + i * s + s / 2 + .8}" font-size="2.2" text-anchor="middle" fill="${q / m > .6 ? "#fff" : "#1b2330"}">${q}</text>` : ""); }).join("")).join("") + "</svg>";
  },
  reseau(v, e, j) {
    const P = filtre(e, "").filter(x => x.b && x.d && a_tout(x, "passe reussi" + (v.f ? " " + v.f : ""))); if (!P.length) return vide("Aucune passe de ce type dans ce filtre.");
    const N = {}, W = {}; P.forEach(x => { [[x.j, x.a], [x.d, x.b]].forEach(([n, p]) => { const q = N[n] = N[n] || [0, 0, 0]; q[0] += p[0]; q[1] += p[1]; q[2]++; }); const k = v.dir ? [x.j, x.d] : [x.j, x.d].sort(); W[k.join("|")] = (W[k.join("|")] || 0) + (v.p ? Math.max(0, x.xt || 0) : 1); });
    const c = n => [N[n][0] / N[n][2], N[n][1] / N[n][2]], m = Math.max(...Object.values(W), 1e-9), mn = Math.max(...Object.values(N).map(q => q[2])), G = D.groupes[e] || {}; let s = "";
    Object.entries(W).forEach(([k, w]) => { if (!w) return; const [a, b] = k.split("|"), A = c(a), B = c(b), o = j && a !== j && b !== j ? .12 : .75, L = Math.hypot(B[0] - A[0], B[1] - A[1]) || 1, u = [(B[0] - A[0]) / L, (B[1] - A[1]) / L], d = v.dir ? .7 : 0; s += `<line opacity="${o}" x1="${A[0] - u[1] * d}" y1="${A[1] + u[0] * d}" x2="${B[0] - u[1] * d - (v.dir ? u[0] * 2.6 : 0)}" y2="${B[1] + u[0] * d - (v.dir ? u[1] * 2.6 : 0)}" stroke="${D.coul[e]}" stroke-width="${.25 + 1.5 * w / m}"${tip(`${a} ${v.dir ? "›" : "–"} ${b} : ${nf(w, 3)}${v.p ? " xT" : ""}`)}/>`; });
    Object.keys(N).forEach(n => { const p = c(n), r = 1.7 + 1.6 * Math.sqrt(N[n][2] / mn); s += `<g${tip(`${nomj(e, n)} : ${N[n][2]} passes données ou reçues`)}><circle cx="${p[0]}" cy="${p[1]}" r="${r}" fill="${v.grp ? CAT[(G[n] || 0) % 8] : "#fff"}" stroke="${D.coul[e]}" stroke-width=".5"/><text x="${p[0]}" y="${p[1] + .8}" font-size="2.3" font-weight="600" text-anchor="middle" fill="${v.grp ? "#fff" : "#1b2330"}">${esc(n)}</text></g>`; });
    return `<p>${P.length} passes. Trait : ${v.p ? "menace gagnée" : "volume"}, maximum ${nf(m, 3)}. Place : moyenne des ballons joués.</p>` + terrain(s);
  },
  radar(v, e, j) {
    if (!j) return vide("Choisir un joueur.");
    const L = v.m.map(k => { const M = D.M[k] || {}, y = M[`${e}:${j}`], A = Object.entries(M).filter(q => q[0].startsWith(e + ":")).map(q => q[1]); return [k, y, A.length > 2 ? Math.max(...A) : 0]; }).filter(q => q[1] != null && q[2] > 0);
    if (L.length < 3) return vide("Moins de trois mesures disponibles pour ce joueur : pas de profil.");
    const n = L.length, p = (i, r) => [50 + r * Math.sin(2 * Math.PI * i / n), 34 - r * Math.cos(2 * Math.PI * i / n)];
    return `<p>Échelle : meilleur de l'équipe sur ce match = bord. Ce n'est pas un percentile.</p><svg viewBox="0 0 100 68" role="img">${[.25, .5, .75, 1].map(r => `<polygon points="${L.map((_, i) => p(i, 24 * r).join()).join(" ")}" fill="none" stroke="#dfe3e8" stroke-width=".25"/>`).join("")}<polygon points="${L.map((q, i) => p(i, 24 * Math.max(0, q[1]) / q[2]).join()).join(" ")}" fill="${D.coul[e]}" fill-opacity=".22" stroke="${D.coul[e]}" stroke-width=".5"/>${L.map((q, i) => { const a = p(i, 27); return `<text x="${a[0]}" y="${a[1]}" font-size="2" text-anchor="${Math.abs(a[0] - 50) < 3 ? "middle" : a[0] > 50 ? "start" : "end"}">${esc((D.noms || {})[q[0]] || q[0])} : ${nf(q[1])}</text>`; }).join("")}</svg>`;
  },
  rose(v, e, j) {
    const n = Array(8).fill(0), P = filtre(e, j).filter(x => x.b && x.f.includes("passe")); if (!P.length) return vide("Aucune passe dans ce filtre.");
    P.forEach(x => n[Math.round(Math.atan2(x.b[1] - x.a[1], x.b[0] - x.a[0]) / (Math.PI / 4) + 8) % 8]++); const m = Math.max(...n), t = ["avant", "avant droite", "droite", "arrière droite", "arrière", "arrière gauche", "gauche", "avant gauche"];
    return `<p>${P.length} passes. Longueur : nombre de passes dans la direction.</p><svg viewBox="0 0 100 60" role="img">` + n.map((q, i) => { const a = i * Math.PI / 4, r = 20 * q / m, p = (d, k) => [50 + k * Math.cos(a + d), 30 + k * Math.sin(a + d)], A = p(-.36, r), B = p(.36, r), C = p(0, 24); return `<path d="M50 30L${A}A${r} ${r} 0 0 1 ${B}Z" fill="${D.coul[e]}" fill-opacity=".75"${tip(`${t[i]} : ${q}`)}/><text x="${C[0]}" y="${C[1] + .7}" font-size="2" text-anchor="${Math.abs(C[0] - 50) < 2 ? "middle" : C[0] > 50 ? "start" : "end"}">${t[i]} ${q}</text>`; }).join("") + "</svg>";
  },
  moyennes(v, e, j) {
    const F = v.phase ? ["avec", "sans"] : [""], O = {}; let s = "";
    F.forEach((f, k) => D.J[e].forEach(n => { let a = 0, b = 0, c = 0; D.pos[`${e}:${n}`].forEach((p, i) => { if (!p || D.t[i] < etat.a || D.t[i] > etat.b) return; const ph = D.poss[i] === (e === "nous" ? 1 : 2) ? "avec" : D.poss[i] ? "sans" : ""; if (f && f !== ph) return; a += p[0] / 10; b += p[1] / 10; c++; }); if (c * (D.t[1] - D.t[0]) < 5) return; let x = a / c, y = b / c; if (e === "adverse") { x = X - x; y = Y - y; } (O[n] = O[n] || [])[k] = [x, y]; }));
    if (!Object.keys(O).length) return vide("Aucune position dans ce filtre.");
    if (v.phase) Object.values(O).forEach(q => q[0] && q[1] && (s += `<line x1="${q[0][0]}" y1="${q[0][1]}" x2="${q[1][0]}" y2="${q[1][1]}" stroke="#9aa4b1" stroke-width=".3"/>`));
    F.forEach((f, k) => Object.entries(O).forEach(([n, q]) => q[k] && (s += `<g opacity="${j && j !== n ? .3 : 1}"${tip(`${nomj(e, n)} ${f}`)}><circle cx="${q[k][0]}" cy="${q[k][1]}" r="2.1" fill="${k ? "#fff" : D.coul[e]}" stroke="${D.coul[e]}" stroke-width=".5"/><text x="${q[k][0]}" y="${q[k][1] + .8}" font-size="2.2" font-weight="600" text-anchor="middle" fill="${k ? "#1b2330" : "#fff"}">${esc(n)}</text></g>`)));
    return (v.phase ? "<p>Rempli : ballon à nous. Vide : ballon à l'adversaire. 5 s de présence au moins.</p>" : "") + terrain(s);
  },
  decision(v, e, j) {
    const L = D.D.filter(d => d.equipe === e && (!j || d.joueur === j) && d.t >= etat.a && d.t <= etat.b); if (!L.length) return vide("Aucune passe avec assez de joueurs visibles dans ce filtre.");
    const k = Math.min(etat.d || 0, L.length - 1), d = v.fixe ? L.reduce((a, b) => b.regret > a.regret ? b : a) : L[k], z = v.v || "valeur", M = Math.max(...d.options.map(o => Math.abs(o.valeur)), 1e-9);
    const s = d.options.map(o => { const ch = o.joueur === d.choisi, me = o.joueur === d.meilleur, c = z === "p" ? (o.p >= .9 ? "#0b3f7f" : o.p >= .7 ? "#4a8ad4" : "#a9c4e6") : o.valeur >= 0 ? clair("#1f6fb2", .35 + .65 * o.valeur / M) : clair("#b8442a", .35 + .65 * -o.valeur / M), t = z === "p" ? Math.round(100 * o.p) + " %" : z === "risque" ? `+${nf(1000 * o.gain * o.p, 0)} / −${nf(1000 * o.danger * (1 - o.p), 0)}` : nf(1000 * o.valeur, 1); return `<g${tip(`${o.joueur} : réussite ${Math.round(100 * o.p)} %, valeur ${nf(1000 * o.valeur, 1)} millièmes de but`)}><line x1="${d.depart[0]}" y1="${d.depart[1]}" x2="${o.vers[0]}" y2="${o.vers[1]}" stroke="${c}" stroke-width="${ch ? 1.1 : .5}" ${ch ? "" : 'stroke-dasharray="1.4 .9"'}/><circle cx="${o.vers[0]}" cy="${o.vers[1]}" r="2" fill="#fff" stroke="${me ? "#1f8a5b" : D.coul[e]}" stroke-width="${me ? .9 : .4}"/><text x="${o.vers[0]}" y="${o.vers[1] + .75}" font-size="2" text-anchor="middle">${esc(o.joueur)}</text>` + texte(o.vers[0], o.vers[1] - 2.7, t, 'text-anchor="middle" font-size="2"') + "</g>"; }).join("");
    return `<p>${mmss(d.t)}, ${nomj(e, d.joueur)} joue vers ${esc(d.choisi)} (trait plein, ${d.resultat === "reussi" ? "réussie" : "ratée"}). Cercle vert : meilleure solution selon le modèle. ${z === "p" ? "Chiffres : réussite attendue." : z === "risque" ? "Chiffres : gain attendu / danger attendu, en millièmes de but." : "Chiffres : valeur attendue, en millièmes de but."} Le modèle ne sait pas ce que le joueur a vu.</p>` + terrain(d.adv.map(a => `<circle cx="${a[0]}" cy="${a[1]}" r="1.2" fill="${D.coul[e === "nous" ? "adverse" : "nous"]}"/>`).join("") + s + `<circle cx="${d.depart[0]}" cy="${d.depart[1]}" r="1.6" fill="${D.coul[e]}"/>`) + (v.fixe ? "<p>Passe où l'écart avec la meilleure solution est le plus grand.</p>" : `<div class=cmd><button data-d="-1">Précédente</button><button data-d="1">Suivante</button><span>${k + 1} sur ${L.length}</span></div>`);
  },
};
function grille(g, nx, ny, f, c, lab) { const w = X / nx, h = Y / ny; return g.map((q, i) => { const t = Math.max(0, Math.min(1, f(q))); return t < .03 && !lab ? "" : `<rect x="${(i % nx * w).toFixed(2)}" y="${(Math.floor(i / nx) * h).toFixed(2)}" width="${(w + .05).toFixed(2)}" height="${(h + .05).toFixed(2)}" fill="${clair(c, .9 * t)}"${lab ? tip(lab(q)) : ""}/>`; }).join(""); }
function frise(B, c) {
  if (!B.length) return vide("Aucune donnée."); const a = Math.max(etat.a, Math.min(...B.map(b => b[0]), D.t[0] ?? 1e9)), z = Math.min(etat.b, Math.max(...B.map(b => b[1]), D.t[D.t.length - 1] ?? 0)), x = t => 2 + 96 * (t - a) / (z - a || 1);
  return `<svg viewBox="0 0 100 13" role="img">${B.filter(b => b[1] > a && b[0] < z).map(b => `<rect x="${x(Math.max(a, b[0]))}" y="1" width="${Math.max(.25, x(Math.min(z, b[1])) - x(Math.max(a, b[0])))}" height="7" fill="${b[3] || c}"${tip(b[2])}/>` + (b[4] ? `<text x="${x(b[0]) + .5}" y="5.4" font-size="2" fill="#fff">${esc(b[4])}</text>` : "")).join("")}<text x="2" y="11.5" font-size="2" fill="#5c6675">${mmss(a)}</text><text x="98" y="11.5" font-size="2" text-anchor="end" fill="#5c6675">${mmss(z)}</text></svg>`;
}
function courbe(S, zero, mom, def) {
  const P = Object.values(S).flat().filter(p => p[1] != null), a = Math.min(...P.map(p => p[0])), z = Math.max(...P.map(p => p[0])); let m = Math.min(...P.map(p => p[1])), M = Math.max(...P.map(p => p[1])); if (zero) { M = Math.max(Math.abs(m), Math.abs(M)); m = -M; } if (m === M) { m -= 1; M += 1; } const g = (M - m) * .06; if (m !== 0) m = m > 0 && m < g ? 0 : m - g; M += g;
  const x = t => 9 + 88 * (t - a) / (z - a || 1), y = v => 36 - 32 * (v - m) / (M - m), G = [0, .25, .5, .75, 1].map(q => m + q * (M - m));
  let s = G.map(v => `<line x1="9" x2="97" y1="${y(v)}" y2="${y(v)}" stroke="#e8ebef" stroke-width=".2"/><text x="8" y="${y(v) + .7}" font-size="2" text-anchor="end" fill="#5c6675">${nf(v)}</text>`).join("");
  if (zero) s += `<line x1="9" x2="97" y1="${y(0)}" y2="${y(0)}" stroke="#5c6675" stroke-width=".25"/>`;
  if (mom) D.moments.forEach(q => q[0] >= a && q[0] <= z && (s += `<line x1="${x(q[0])}" x2="${x(q[0])}" y1="4" y2="36" stroke="#5c6675" stroke-dasharray=".8 .6" stroke-width=".25"/>` + texte(x(q[0]) + .5, 5.5, q[1].replace("_", " "), 'font-size="1.8"')));
  Object.entries(S).forEach(([e, L]) => { const G = L.slice(1).map((q, i) => q[0] - L[i][0]).sort((a, b) => a - b), saut = def ? 1e9 : Math.max(20, 1.6 * (G[Math.floor(G.length / 2)] || 0)); let d = "", p = null; L.forEach(q => { if (q[1] == null) { p = null; return; } d += `${p && q[0] - p[0] <= saut ? "L" : "M"}${x(q[0]).toFixed(2)} ${y(q[1]).toFixed(2)}`; p = q; }); s += `<path d="${d}" fill="none" stroke="${D.coul[e]}" stroke-width=".45"/>`; const pas = Math.max(1, Math.ceil(L.length / 150)); L.forEach((q, i) => { if (i % pas === 0 && q[1] != null) s += `<circle cx="${x(q[0])}" cy="${y(q[1])}" r="1" fill="transparent"${tip(`${mmss(q[0])} ${D.eq[e]} : ${nf(q[1])}`)}/>`; }); });
  return legende(Object.keys(S).map(e => [D.coul[e], D.eq[e]])) + `<svg viewBox="0 0 100 41" role="img">${s}<text x="9" y="39.5" font-size="2" fill="#5c6675">${mmss(a)}</text><text x="97" y="39.5" font-size="2" text-anchor="end" fill="#5c6675">${mmss(z)}</text></svg>`;
}

// ------------------------------------------------ rejeu 2D
let minuterie = null;
function rejeu(el, v) {
  if (!D.t.length) { el.innerHTML = vide("Il manque les positions des joueurs."); return; }
  const C = [["controle", "Contrôle du terrain"], ["voronoi", "Voronoï"], ["bloc", "Enveloppe"], ["lignes", "Lignes"], ["traces", "Traces"], ["fantome", "Place habituelle"]], on = new Set(v.c || []); let i = Math.max(0, D.t.findIndex(t => t >= etat.a)), marche = false;
  const A = (v.aller && D.aller[v.aller]) || [];
  el.innerHTML = `<div id=scene></div><div class=cmd><button id=play>Lecture</button><input type=range min=0 max=${D.t.length - 1} value=${i} aria-label="Temps"><span id=quand></span></div><div class=cmd>${C.map(([k, n]) => `<label><input type=checkbox data-c=${k} ${on.has(k) ? "checked" : ""}>${n}</label>`).join("")}</div>${v.aller ? `<div class=cmd>${A.length ? A.map(a => `<button data-t=${a[0]}>${mmss(a[0])} ${esc(D.eq[a[1]])}</button>`).join("") : "Aucun moment de ce type codé."}</div>` : ""}<div class=cmd id=mesures></div>`;
  const env = P => { P = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]); const c = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), f = Q => { const h = []; Q.forEach(p => { while (h.length > 1 && c(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); }); return h.slice(0, -1); }; return [...f(P), ...f([...P].reverse())]; };
  const dessine = () => {
    const P = {}; EQ.forEach(e => P[e] = D.J[e].map(n => { const p = D.pos[`${e}:${n}`][i]; return p && [p[0] / 10, p[1] / 10, n]; })); let fond = "", s = "";
    if (on.has("controle") && D.G.pc) { let k = D.G.pc_t.findIndex(t => t >= D.t[i]); if (k < 0) k = D.G.pc_t.length - 1; if (Math.abs(D.G.pc_t[k] - D.t[i]) <= 1.5) { const b = atob(D.G.pc[k]); fond = Array.from(b, (c, q) => { const u = c.charCodeAt(0) / 255 - .5; return `<rect x="${q % 35 * 3}" y="${(Math.floor(q / 35) * 68 / 22).toFixed(2)}" width="3.05" height="3.14" fill="${clair(D.coul[u > 0 ? "nous" : "adverse"], .5 * Math.abs(u) * 2)}"/>`; }).join(""); } }
    if (on.has("voronoi")) { const T = EQ.flatMap(e => P[e].filter(Boolean).map(p => [...p, e])); if (T.length) for (let a = 0; a < 70; a++) for (let b = 0; b < 45; b++) { const x = a * 1.5 + .75, y = b * 1.511 + .755; let m = 1e9, m2 = 1e9, q = null; T.forEach(t => { const d = (t[0] - x) ** 2 + (t[1] - y) ** 2; if (d < m) { m2 = m; m = d; q = t; } else if (d < m2) m2 = d; }); fond += `<rect x="${a * 1.5}" y="${(b * 1.511).toFixed(2)}" width="1.55" height="1.56" fill="${clair(D.coul[q[3]], Math.sqrt(m2) - Math.sqrt(m) < 1 ? .5 : .16)}"/>`; } }
    EQ.forEach((e, k) => {
      const Q = P[e].filter(Boolean), c = D.coul[e];
      if (on.has("bloc") && Q.length > 2) s += `<polygon points="${env(Q).map(p => p[0] + "," + p[1]).join(" ")}" fill="${c}" fill-opacity=".1" stroke="${c}" stroke-width=".35"/>`;
      if (on.has("lignes")) D.lig[i][k].forEach(g => { const L = g.map(n => P[e][n]).filter(Boolean); if (L.length > 1) s += `<polyline points="${L.map(p => p[0] + "," + p[1]).join(" ")}" fill="none" stroke="${c}" stroke-width=".5" stroke-dasharray="1.2 .7"/>`; });
      if (on.has("traces")) D.J[e].forEach(n => { const L = D.pos[`${e}:${n}`].slice(Math.max(0, i - 20), i + 1).filter(Boolean); if (L.length > 1) s += `<polyline points="${L.map(p => p[0] / 10 + "," + p[1] / 10).join(" ")}" fill="none" stroke="${c}" stroke-opacity=".45" stroke-width=".6"/>`; });
      if (on.has("fantome")) D.J[e].forEach((n, q) => { const f = (D.fant[`${e}:${n}`] || [])[i], p = P[e][q]; if (f && p) s += `<line x1="${p[0]}" y1="${p[1]}" x2="${f[0] / 10}" y2="${f[1] / 10}" stroke="${c}" stroke-width=".2"/><circle cx="${f[0] / 10}" cy="${f[1] / 10}" r="1.5" fill="none" stroke="${c}" stroke-width=".3" stroke-dasharray=".6 .5"/>`; });
      Q.forEach(p => s += `<g${tip(`${D.eq[e]} ${nomj(e, p[2])}`)}><circle cx="${p[0]}" cy="${p[1]}" r="1.75" fill="${c}" stroke="#fff" stroke-width=".3" opacity="${etat.j && (etat.j !== p[2] || (etat.e && etat.e !== e)) ? .45 : 1}"/><text x="${p[0]}" y="${p[1] + .7}" font-size="1.9" font-weight="600" text-anchor="middle" fill="#fff">${esc(p[2].slice(0, 3))}</text></g>`);
    });
    const b = D.ball[i]; if (b) s += `<circle cx="${b[0] / 10}" cy="${b[1] / 10}" r=".8" fill="#fff" stroke="#111" stroke-width=".35"/>`;
    $("#scene", el).innerHTML = legende(EQ.map(e => [D.coul[e], D.eq[e]])) + terrain(s, fond); $("#quand", el).textContent = `${mmss(D.t[i])} · ${["ballon à personne", "ballon : " + D.eq.nous, "ballon : " + D.eq.adverse][D.poss[i]]}${b ? "" : " · ballon non reconstruit"}`; $("input[type=range]", el).value = i;
    $("#mesures", el).innerHTML = EQ.map(e => { const g = k => { const L = (D.S[k] || {})[e]; const q = L && L.reduce((a, p) => Math.abs(p[0] - D.t[i]) < Math.abs(a[0] - D.t[i]) ? p : a); return q && Math.abs(q[0] - D.t[i]) < 1 ? nf(q[1], 0) : "–"; }; return `<span>${esc(D.eq[e])} : largeur ${g("largeur")} m, profondeur ${g("profondeur")} m, dernière ligne ${g("ligne_basse")} m, terrain contrôlé ${g("controle")} %</span>`; }).join("");
  };
  const stop = () => { marche = false; clearInterval(minuterie); $("#play", el).textContent = "Lecture"; };
  $("#play", el).onclick = () => { if (marche) return stop(); marche = true; $("#play", el).textContent = "Pause"; minuterie = setInterval(() => { if (i >= D.t.length - 1 || D.t[i] > etat.b) return stop(); i++; dessine(); }, 1000 * (D.t[1] - D.t[0])); };
  $("input[type=range]", el).oninput = ev => { i = +ev.target.value; dessine(); };
  el.querySelectorAll("[data-c]").forEach(c => c.onchange = () => { c.checked ? on.add(c.dataset.c) : on.delete(c.dataset.c); dessine(); });
  el.querySelectorAll("[data-t]").forEach(c => c.onclick = () => { i = Math.max(0, D.t.findIndex(t => t >= +c.dataset.t - 1)); dessine(); });
  dessine();
}

// ------------------------------------------------ pages
const uneSeule = v => ["temps", "barres"].includes(v.type) || (v.type === "bandes" && v.s !== "systeme") || (v.type === "grille" && v.g === "xt");
function vue(k, extra = {}) {
  const v = { ...VUES[k], ...extra }, t = q => `<section class=fig><h2>${esc(v.nom)}${q ? " · " + esc(D.eq[q]) : ""}${etat.j ? " · " + esc(etat.j) : ""}</h2>`;
  if (uneSeule(v)) return t(etat.e).replace("class=fig", 'class="fig seul"') + T[v.type](v, etat.e, etat.j) + "</section>";
  return `<div class=duo>${(etat.e ? [etat.e] : EQ).map(e => t(e) + T[v.type](v, e, etat.j) + "</section>").join("")}</div>`;
}
function bulles() {
  const b = $("#bulle"); document.addEventListener("pointermove", e => { const g = e.target.closest && e.target.closest("[data-tip]"); if (!g) { b.style.display = "none"; return; } b.textContent = g.dataset.tip; b.style.display = "block"; b.style.left = Math.min(innerWidth - b.offsetWidth - 8, e.clientX + 12) + "px"; b.style.top = Math.max(4, e.clientY - 34) + "px"; });
}
function explorer() {
  bulles(); const fam = [...new Set(Object.values(VUES).map(v => v.fam))];
  $("#barre").innerHTML = `<label>Vue<select id=sv>${fam.map(f => `<optgroup label="${f}">${Object.entries(VUES).filter(v => v[1].fam === f).map(([k, v]) => `<option value=${k}>${esc(v.nom)}</option>`).join("")}</optgroup>`).join("")}</select></label><label>Équipe<select id=se><option value="">Les deux</option>${EQ.map(e => `<option value=${e}>${esc(D.eq[e])}</option>`).join("")}</select></label><label>Joueur<select id=sj></select></label><label>De (min:s)<input id=sa size=6 placeholder="début"></label><label>À (min:s)<input id=sb size=6 placeholder="fin"></label><label id=lm hidden>Mesure<select id=sm>${Object.keys(D.M).sort((a, b) => (D.noms[a] || a).localeCompare(D.noms[b] || b, "fr")).map(k => `<option value=${k}>${esc(D.noms[k] || k)}</option>`).join("")}</select></label>`;
  const js = () => $("#sj").innerHTML = `<option value="">Toute l'équipe</option>` + D.joueurs.filter(p => !etat.e || p[0] === etat.e).map(p => `<option value="${p[0]}:${p[1]}">${etat.e ? "" : esc(D.eq[p[0]]) + " "}${esc(nomj(p[0], p[1]))}</option>`).join("");
  const sec = (s, d) => { const m = s.trim().match(/^(\d+)(?::(\d{1,2}))?$/); return m ? +m[1] * 60 + +(m[2] || 0) : d; };
  const go = () => { clearInterval(minuterie); $("#lm").hidden = VUES[etat.v].b !== "*"; const m = $("#vue"); if (VUES[etat.v].type === "rejeu") { m.innerHTML = `<section class=fig><h2>${esc(VUES[etat.v].nom)}</h2><div id=rj></div></section>`; rejeu($("#rj"), VUES[etat.v]); } else m.innerHTML = vue(etat.v); m.querySelectorAll("[data-d]").forEach(b => b.onclick = () => { etat.d = Math.max(0, (etat.d || 0) + +b.dataset.d); go(); }); history.replaceState(null, "", "#" + etat.v); };
  js(); if (VUES[location.hash.slice(1)]) etat.v = location.hash.slice(1); $("#sv").value = etat.v; etat.m = $("#sm").value = D.M.total_passes ? "total_passes" : $("#sm").value;
  $("#sv").onchange = e => { etat.v = e.target.value; go(); }; $("#se").onchange = e => { etat.e = e.target.value; etat.j = ""; etat.d = 0; js(); go(); };
  $("#sj").onchange = e => { const v = e.target.value; etat.d = 0; if (v) { const k = v.indexOf(":"); etat.e = v.slice(0, k); etat.j = v.slice(k + 1); $("#se").value = etat.e; js(); $("#sj").value = v; } else etat.j = ""; go(); };
  $("#sa").onchange = e => { etat.a = sec(e.target.value, 0); go(); }; $("#sb").onchange = e => { etat.b = sec(e.target.value, 1e9); go(); }; $("#sm").onchange = e => { etat.m = e.target.value; go(); };
  go();
}
function rapport(L) {
  $("#figs").innerHTML = L.map(k => vue(k, { fixe: 1 })).join("").replace(/<section class="?fig(?: seul")?>(?:(?!<\/section>)[\s\S])*?<div class=vide>[\s\S]*?<\/section>/g, "").replace(/<\/?div class=duo>/g, "");
}
