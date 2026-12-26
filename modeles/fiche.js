// Schémas des fiches (outils/fiche.py). S'appuie sur explorateur.js. F : données de la fiche.
const FAM = { "Avec ballon": "#2a78d6", "Progression": "#1f8a5b", "Défense": "#7a4fc9", "Attaque": "#b26a00" };
const G = { gris: "#4d5766", trait: "#dfe3e8", encre: "#1b2330" };
const mots = (s, n) => s.split(" ").reduce((L, m) => { const d = L[L.length - 1]; d && (d + " " + m).length <= n ? L[L.length - 1] = d + " " + m : L.push(m); return L; }, []);

const C = {
  polaire() {
    const L = F.polaire, n = L.length, R = 62, r0 = 13, cx = 125, cy = 104, a = i => 2 * Math.PI * i / n - Math.PI / 2, p = (t, r) => `${(cx + r * Math.cos(t)).toFixed(2)} ${(cy + r * Math.sin(t)).toFixed(2)}`;
    const part = (i, r) => { const u = a(i) + .012, v = a(i + 1) - .012; return `M${p(u, r0)}L${p(u, r)}A${r} ${r} 0 0 1 ${p(v, r)}L${p(v, r0)}A${r0} ${r0} 0 0 0 ${p(u, r0)}Z`; };
    let s = "";
    L.forEach((q, i) => {
      const t = a(i + .5), c = FAM[q.fam], r = q.q == null ? r0 : r0 + (R - r0) * Math.max(0, q.q) / 100, x = cx + (R + 7) * Math.cos(t), y = cy + (R + 7) * Math.sin(t), an = Math.abs(Math.cos(t)) < .25 ? "middle" : Math.cos(t) > 0 ? "start" : "end";
      s += `<path d="${part(i, R)}" fill="#f0f2f5"/>` + (r > r0 + .5 ? `<path d="${part(i, r)}" fill="${c}"/>` : "");
      const m = mots(q.nom, 13), h = y - (m.length * 7.2) / 2 + (Math.sin(t) < -.8 ? -6 : Math.sin(t) > .8 ? 8 : 3);
      s += `<text x="${x}" y="${h}" text-anchor="${an}" font-size="9.5" font-weight="700" fill="${q.val == null ? G.gris : c}">${q.val == null ? "non mesuré" : esc(q.val)}</text>` + m.map((w, k) => `<text x="${x}" y="${h + 8 + 7.4 * k}" text-anchor="${an}" font-size="7.2" fill="${G.encre}">${esc(w)}</text>`).join("");
    });
    [.5, 1].forEach(q => s += `<circle cx="${cx}" cy="${cy}" r="${r0 + (R - r0) * q}" fill="none" stroke="#fff" stroke-opacity="${q < 1 ? .7 : 0}" stroke-width=".6" stroke-dasharray="2 2"/>`);
    return legende([...new Set(L.map(q => q.fam))].map(f => [FAM[f], f])) + `<svg viewBox="0 14 250 180" role="img" aria-label="Profil">${s}</svg>`;
  },
  carte() {
    const E = filtre(F.e, F.j), c = D.coul[F.e], ty = x => x.f.includes("passe") || x.f.includes("centre"), P = E.filter(x => ty(x) && x.b), S = E.filter(x => x.f.includes("tir")), Q = E.filter(x => x.f.includes("recup") || x.f.includes("interception")), Z = E.filter(x => x.f.includes("perte"));
    if (!P.length && !S.length && !Q.length) return vide("Aucun ballon localisé dans l'extrait.");
    const ok = P.filter(x => x.f.includes("reussi")), ko = P.filter(x => !x.f.includes("reussi")), pt = (x, f, t) => `<circle cx="${x.a[0]}" cy="${x.a[1]}" r="1.15" fill="${f}" stroke="${t}" stroke-width=".45"/>`;
    const w = P.length > 40 ? .3 : .45, L = [[c, `passe réussie (${ok.length})`], ["#8b95a3", `passe ratée (${ko.length})`], ["#1f8a5b", `ballon gagné (${Q.length})`]];
    if (Z.length) L.push(["#1b2330", `perte (${Z.length})`]); if (S.length) L.push(["#b26a00", `tir (${S.length})`]);
    return legende(L) + terrain(ko.map(x => fleche(x, "#8b95a3", w)).join("") + ok.map(x => fleche(x, c, w)).join("") + Q.map(x => pt(x, "#1f8a5b", "#fff")).join("") + Z.map(x => pt(x, "#1b2330", "#fff")).join("") + S.map(x => `<path d="M${x.a[0]} ${x.a[1] - 1.7}l1.5 2.6h-3z" fill="#b26a00" stroke="#fff" stroke-width=".3"/>`).join(""));
  },
  chaleur() { return D.pos[`${F.e}:${F.j}`] ? T.chaleur({ src: "pos" }, F.e, F.j).replace(/^<p>.*?<\/p>/, "") : vide("Joueur non suivi dans la vidéo."); },
  rose() {
    const P = filtre(F.e, F.j).filter(x => x.b && x.f.includes("passe")), n = Array(8).fill(0); if (!P.length) return vide("Aucune passe localisée.");
    P.forEach(x => n[Math.round(Math.atan2(x.b[1] - x.a[1], x.b[0] - x.a[0]) / (Math.PI / 4) + 8) % 8]++);
    const m = Math.max(...n), t = ["vers l'avant", "avant droite", "à droite", "arrière droite", "en arrière", "arrière gauche", "à gauche", "avant gauche"], R = 42, cx = 100, cy = 62, p = (d, k) => `${(cx + k * Math.cos(d)).toFixed(2)} ${(cy + k * Math.sin(d)).toFixed(2)}`;
    return `<p>${P.length} passes. Le but adverse est à droite.</p><svg viewBox="0 0 200 124" role="img">` + n.map((q, i) => { const a = i * Math.PI / 4, r = R * q / m, w = (d, k) => `M${cx} ${cy}L${p(a - d, k)}A${k} ${k} 0 0 1 ${p(a + d, k)}Z`, c = Math.cos(a), y = cy + (R + 8) * Math.sin(a) + 1; return `<path d="${w(.37, R)}" fill="#f0f2f5"/>` + (q ? `<path d="${w(.37, r)}" fill="${D.coul[F.e]}"/>` : "") + `<text x="${cx + (R + 6) * c}" y="${y}" font-size="7.6" text-anchor="${Math.abs(c) < .1 ? "middle" : c > 0 ? "start" : "end"}"><tspan font-weight="700">${q}</tspan> ${t[i]}</text>`; }).join("") + "</svg>";
  },
  reseau() {
    const L = F.partenaires; if (!L.length) return vide("Aucune passe réussie avec un partenaire identifié.");
    const m = Math.max(...L.flatMap(q => [q[1], q[2]])), h = 15, c = D.coul[F.e], n = q => (D.qui || {})[`${F.e}:${q}`] || (/^\d+$/.test(q) ? "n° " : "") + q, g = L.some(q => (D.qui || {})[`${F.e}:${q[0]}`]) ? 58 : 34;
    return legende([[c, "donne le ballon"], [clair(c, .4), "reçoit le ballon"]]) + `<svg viewBox="0 0 200 ${L.length * h + 2}" role="img">` + L.map((q, i) => { const y = i * h; return `<text x="${g}" y="${y + 9}" text-anchor="end" font-size="8" font-weight="600">${esc(n(q[0]))}</text>` + [[q[1], c, 0], [q[2], clair(c, .4), 5.8]].map(([v, f, d]) => `<rect x="${g + 4}" y="${y + 1 + d}" width="${Math.max(.6, (176 - g) * v / m)}" height="5" rx="1" fill="${f}"/><text x="${g + 7 + (176 - g) * v / m}" y="${y + 5.6 + d}" font-size="6.2" fill="${G.encre}">${v}</text>`).join(""); }).join("") + "</svg>";
  },
  rythme() {
    const E = filtre(F.e, F.j).filter(x => x.f.includes("touche") && !x.f.includes("reception")), a = F.couv[0][0], z = F.couv[F.couv.length - 1][1], d = z - a, pas = d > 2400 ? 300 : d > 600 ? 120 : d > 180 ? 30 : 10, n = Math.ceil(d / pas), N = Array(n).fill(0);
    E.forEach(x => N[Math.min(n - 1, Math.max(0, Math.floor((x.t - a) / pas)))]++);
    const m = Math.max(...N, 1), w = 190 / n, code = i => F.couv.some(q => q[0] < a + (i + 1) * pas && q[1] > a + i * pas);
    return `<svg viewBox="0 0 200 96" role="img">` + N.map((v, i) => `<rect x="${5 + i * w + .8}" y="${78 - 66 * v / m}" width="${w - 1.6}" height="${Math.max(.6, 66 * v / m)}" rx="1.2" fill="${v ? D.coul[F.e] : code(i) ? "#c5ccd5" : "#fff"}"/>` + (v ? `<text x="${5 + (i + .5) * w}" y="${75 - 66 * v / m}" text-anchor="middle" font-size="6.5">${v}</text>` : "")).join("") + `<text x="5" y="89" font-size="6.5" fill="${G.gris}">${mmss(a)}</text><text x="195" y="89" font-size="6.5" text-anchor="end" fill="${G.gris}">${mmss(z)}</text><text x="100" y="89" font-size="6.5" text-anchor="middle" fill="${G.gris}">tranches de ${pas < 60 ? pas + " s" : pas / 60 + " min"}</text></svg>`;
  },
  // barres en miroir : une équipe de chaque côté. Chaque ligne a sa propre échelle sauf si commune.
  miroir_(L, commune, u = "") {
    const h = 25, W = 260, m = 130, l = 82, M0 = Math.max(...L.flatMap(q => [q[1] || 0, q[2] || 0]), 1e-9);
    return legende([[D.coul.nous, D.eq.nous], [D.coul.adverse, D.eq.adverse]]) + `<svg viewBox="0 0 ${W} ${L.length * h}" role="img">` + L.map((q, i) => {
      const y = i * h, M = commune ? M0 : Math.max(q[1] || 0, q[2] || 0, 1e-9), b = (v, s, c) => { const w = l * (v || 0) / M; return (v ? `<rect x="${s < 0 ? m - 2 - w : m + 2}" y="${y + 11}" width="${w}" height="9" rx="1.5" fill="${c}"/>` : "") + `<text x="${m + s * (w + 6)}" y="${y + 18.6}" font-size="8.4" font-weight="650" text-anchor="${s < 0 ? "end" : "start"}">${v == null ? (commune ? "trop peu" : "non mesuré") : nf(v) + u}</text>`; };
      return `<text x="${m}" y="${y + 7.5}" font-size="8" text-anchor="middle" fill="${G.gris}">${esc(q[0])}</text>` + b(q[1], -1, D.coul.nous) + b(q[2], 1, D.coul.adverse);
    }).join("") + "</svg>";
  },
  miroir() { return C.miroir_(F.miroir, false); },
  phases() { return F.phases.length ? C.miroir_(F.phases, true, " %") : vide("Il manque les positions des deux équipes."); },
  zones(e) {
    const q = F.zones[e]; if (!q.z || q.n < 10) return vide(`${esc(D.eq[e])} : ${q.n} action${q.n > 1 ? "s" : ""} localisée${q.n > 1 ? "s" : ""}, trop peu pour une répartition.`); const m = Math.max(...q.z.flat());
    return `<p>${esc(D.eq[e])}, ${q.n} actions</p>` + terrain(q.z.map((r, b) => r.map((v, a) => `<text x="${a * 35 + 17.5}" y="${b * 22.67 + 12.8}" font-size="4.6" font-weight="700" text-anchor="middle" fill="${v / m > .6 ? "#fff" : G.encre}">${nf(v, 0)} %</text>`).join("")).join(""), q.z.map((r, b) => r.map((v, a) => `<rect x="${a * 35}" y="${b * 22.67}" width="35" height="22.67" fill="${clair(D.coul[e], .08 + .85 * v / m)}" stroke="#fff" stroke-width=".5"/>`).join("")).join(""));
  },
  places(e) { return `<p>${esc(D.eq[e])}</p>` + T.moyennes({}, e, "").replace(/^<p>.*?<\/p>/, ""); },
  lignes(e) { return `<p>${esc(D.eq[e])}</p>` + T.actions({ f: "casse reussi" }, e, "").replace(/^<p>.*?<\/p>/, ""); },
  reseaux(e) { return `<p>${esc(D.eq[e])}</p>` + T.reseau({}, e, "").replace(/^<p>(\d+ passes).*?<\/p>/, "<p>$1</p>"); },
  indice() {
    const L = F.indice, h = 17, x0 = 74, w = 112, x = v => x0 + w * v / 10;
    return `<svg viewBox="0 0 210 ${L.length * h + 4}" role="img" aria-label="Notes des sept dimensions">` + L.map(([n, v, p], i) => { const y = i * h + 3; return `<text x="0" y="${y + 6}" font-size="7.2" font-weight="650" fill="${G.encre}">${esc(n)}</text><text x="0" y="${y + 12.5}" font-size="5.4" fill="${G.gris}">poids ${p} %</text><rect x="${x0}" y="${y + 1}" width="${w}" height="7" rx="2" fill="#f0f2f5"/>` + (v == null ? `<text x="${x0 + 3}" y="${y + 6.6}" font-size="5.6" fill="${G.gris}">non mesurée, sans effet sur la note</text>` : `<rect x="${x0}" y="${y + 1}" width="${Math.max(1, w * v / 10)}" height="7" rx="2" fill="${p ? "var(--c)" : "#b9c1cb"}"/><text x="${x0 + w + 4}" y="${y + 7}" font-size="8" font-weight="700" fill="${G.encre}">${v.toFixed(1).replace(".", ",")}</text>`); }).join("") + `<line x1="${x(6)}" x2="${x(6)}" y1="1" y2="${L.length * h - 4}" stroke="${G.encre}" stroke-width=".8"/></svg>`;
  },
  suivi() {
    return F.suivi.map(s => {
      const P = s.points, c = s.sens > 0 ? "#1f7a4f" : s.sens < 0 ? "#a8501c" : G.gris, t = `<h2>${esc(s.nom)}</h2>`; if (!P.length) return `<div class=fig>${t}${vide("Non mesuré")}</div>`;
      const v = P.map(p => p[1]), M = Math.max(...v, s.avant || 0) * 1.12 || 1, x = i => P.length > 1 ? 8 + 104 * i / (P.length - 1) : 60, y = q => 35 - 30 * q / M;
      const f = s.etat === "en hausse" ? "▲ " : s.etat === "en baisse" ? "▼ " : "";
      return `<div class=fig>${t}<div><span class=val>${s.mois == null ? "–" : nf(s.mois)}</span> <span class=etat style="color:${c}">${f}${esc(s.etat)}</span></div><p>${s.avant == null ? "pas de match avant ce mois" : `avant : ${nf(s.avant)} sur ${s.na} match${s.na > 1 ? "s" : ""}`}</p><svg viewBox="0 0 120 44" role="img"><line x1="4" x2="116" y1="35" y2="35" stroke="${G.trait}" stroke-width=".6"/>` + (s.avant == null ? "" : `<line x1="4" x2="116" y1="${y(s.avant)}" y2="${y(s.avant)}" stroke="${G.gris}" stroke-width=".6" stroke-dasharray="2.5 2"/>`) + `<path d="${P.map((p, i) => (i ? "L" : "M") + x(i) + " " + y(p[1])).join("")}" fill="none" stroke="var(--c)" stroke-width="1.3" stroke-opacity=".55"/>` + P.map((p, i) => `<circle cx="${x(i)}" cy="${y(p[1])}" r="2.5" fill="${p[2] ? "var(--c)" : "#fff"}" stroke="var(--c)" stroke-width="1.1"/>`).join("") + `<text x="4" y="42" font-size="5.6" fill="${G.gris}">${P[0][0].slice(8)}/${P[0][0].slice(5, 7)}</text>${P.length > 1 ? `<text x="116" y="42" font-size="5.6" text-anchor="end" fill="${G.gris}">${P[P.length - 1][0].slice(8)}/${P[P.length - 1][0].slice(5, 7)}</text>` : ""}</svg></div>`;
    }).join("");
  },
};
function dessiner() { document.querySelectorAll("[data-f]").forEach(el => { el.innerHTML = C[el.dataset.f](el.dataset.e); }); }
