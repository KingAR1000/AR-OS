// SPDX-License-Identifier: GPL-3.0-or-later
"use strict";
const $ = (q, el = document) => el.querySelector(q), $$ = (q, el = document) => [...el.querySelectorAll(q)];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ramp = (v, a, b) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const root = document.documentElement, calm = matchMedia("(prefers-reduced-motion: reduce)"), fine = matchMedia("(hover: hover) and (pointer: fine)");
const NIGHT = -3, DAY = 3;

/* ---------- the wallpaper ---------- */
const canvas = $("#wall");
const wall = { day: NIGHT, flow: 0, light: [-.287, -.958], ready: false, scale: 1 };

function program(gl, frag) {
  const make = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const p = gl.createProgram();
  gl.attachShader(p, make(gl.VERTEX_SHADER, "attribute vec2 a;void main(){gl_Position=vec4(a,0,1);}"));
  gl.attachShader(p, make(gl.FRAGMENT_SHADER, frag));
  gl.linkProgram(p);
  return gl.getProgramParameter(p, gl.LINK_STATUS) ? p : null;
}
async function startWall() {
  const gl = canvas.getContext("webgl", { antialias: false, alpha: false, powerPreference: "low-power" });
  if (!gl) return;
  const p = program(gl, await (await fetch("/wall.frag")).text());
  if (!p) return;
  gl.useProgram(p);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.bindAttribLocation(p, 0, "a");
  gl.vertexAttribPointer(gl.getAttribLocation(p, "a"), 2, gl.FLOAT, false, 0, 0);
  const at = Object.fromEntries(["size", "flow", "day", "light"].map(n => [n, gl.getUniformLocation(p, n)]));
  wall.draw = () => {
    const k = Math.min(devicePixelRatio, 2) * wall.scale, w = Math.round(canvas.clientWidth * k), h = Math.round(canvas.clientHeight * k);
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); }
    gl.uniform2f(at.size, w, h);
    gl.uniform1f(at.flow, wall.flow);
    gl.uniform1f(at.day, wall.day);
    gl.uniform2f(at.light, ...wall.light);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  canvas.addEventListener("webglcontextlost", () => { wall.ready = false; root.classList.remove("live"); });
  wall.ready = true;
  wall.draw();
  root.classList.add("live");
}

// The edge between night and day, as screen points: the same curve as in wall.frag.
function coastline(day) {
  const W = innerWidth, H = innerHeight, zoom = Math.max(1, .95 * H / W), R = 1.15, turn = 47 * Math.PI / 180, pts = [];
  const put = (x, y) => pts.push([((x - .8) / zoom) * H + W / 2, ((y - .5) / zoom + .5) * H]);
  put(.98 + day, -9);
  for (let i = 0; i <= 14; i++) { const a = turn * i / 14, r = Math.max(0, R + day); put(-.17 + r * Math.cos(a), -.37 + r * Math.sin(a)); }
  for (let i = 14; i >= 0; i--) { const a = turn * i / 14, r = Math.max(0, R - day); put(1.358 - r * Math.cos(a), 1.35 - r * Math.sin(a)); }
  put(.208 + day, 9);
  return pts;
}

/* ---------- the opening scene ---------- */
const stage = $(".stage"), hero = $(".hero"), scene = $(".scene"), wins = $$(".win"), caps = [$("#cap1"), $("#cap2")];
for (const w of wins) {
  for (const mode of ["dark", "light"]) {
    const face = document.createElement("div"), img = new Image();
    face.className = "face " + mode;
    face.innerHTML = '<div class="tb"><i></i><i></i><i></i><span></span></div>';
    $("span", face).textContent = w.dataset.title;
    img.src = `/img/${w.dataset.img}-${mode}.webp`;
    img.alt = "";
    img.width = w.dataset.w; img.height = w.dataset.h;
    face.append(img);
    w.append(face);
  }
}
const moving = () => root.classList.contains("motion");
let shown = -1;
function drawScene(p) {
  const rise = ramp(p, .02, .34), wide = innerWidth > 760, out = ramp(p, .04, .24);
  hero.style.transform = `translateY(${-out * 12}vh) scale(${1 - out * .12})`;
  hero.style.opacity = 1 - out;
  hero.style.visibility = out === 1 ? "hidden" : "";
  scene.style.transform = `translateY(${(1 - rise) * 58}vh) rotateX(${(1 - rise) * 48}deg) scale(${1.12 - rise * .12})`;
  const part = ramp(p, .1, .42), go = wide ? 1 : .35;
  wins[0].style.transform = `translate3d(${-part * 5 * go}vw, ${(1 - part) * 5}vh, 0)`;
  wins[1].style.transform = `translate3d(${part * 5 * go}vw, ${(1 - part) * 11}vh, 60px)`;
  const show = [ramp(p, .24, .34) * (1 - ramp(p, .45, .52)), ramp(p, .72, .82)];
  caps.forEach((c, i) => { c.style.opacity = show[i]; c.style.transform = `translateY(${(1 - show[i]) * (i || p < .4 ? 28 : -28)}px)`; });
  return p < .5 ? NIGHT : p > .78 ? DAY : -1.5 + 3.3 * (p - .5) / .28;
}
function clipWindows(day) {
  const edge = Math.abs(day) >= 3 ? null : coastline(day);
  for (const w of wins) {
    const face = $(".light", w);
    if (!edge) { face.style.clipPath = day > 0 ? "none" : "inset(0 100% 0 0)"; continue; }
    const r = w.getBoundingClientRect(), k = r.width / w.offsetWidth;
    const pts = [[r.left - 99, -9999], ...edge, [r.left - 99, 9999]].map(([x, y]) => `${((x - r.left) / k).toFixed(1)}px ${((y - r.top) / k).toFixed(1)}px`);
    face.style.clipPath = `polygon(${pts})`;
  }
}

/* ---------- one loop for everything that follows the scroll ---------- */
const bar = $(".menubar"), dock = $(".dock"), marks = $$("[data-theme]"), lines = $$(".no li"), rows = $$(".icons div"), night = $(".sheet.dark");
const tabs = $$(".dock a"), places = tabs.map(a => document.getElementById(a.dataset.for));
let y = scrollY, last = 0, idle = 0, slow = 0, aim = [...wall.light], frames = 0;
function themeAt(py) {
  let t = "night";
  for (const m of marks) { const r = m.getBoundingClientRect(); if (r.top <= py && r.bottom > py) t = m.dataset.theme; }
  return t === "wall" ? (wall.day > .2 ? "day" : "night") : t;
}
function frame(now) {
  const dt = Math.min(50, now - last || 16);
  last = now;
  const target = scrollY, before = y;
  y = moving() ? y + (target - y) * (1 - Math.exp(-dt / 90)) : target;
  if (Math.abs(target - y) < .3) y = target;
  const H = innerHeight;
  let day = NIGHT;
  if (moving()) {
    const p = clamp(y / (stage.offsetHeight - H));
    if (y <= stage.offsetHeight || shown !== 1) { day = drawScene(p); clipWindows(day); shown = p; }
    if (p === 1) day = DAY;
    lines.forEach(li => { const r = li.getBoundingClientRect(); li.style.setProperty("--on", ramp(r.top, H * .82, H * .5).toFixed(3)); });
  }
  if (night.getBoundingClientRect().top < H * .1) day = NIGHT;
  const seen = marks.some(m => m.dataset.theme === "wall" && m.getBoundingClientRect().bottom > 0 && m.getBoundingClientRect().top < H);
  wall.light = wall.light.map((v, i) => v + (aim[i] - v) * (1 - Math.exp(-dt / 260)));
  if (moving() && !slow) idle += dt * .0000075;
  wall.flow = .0 - idle - (moving() ? y / H * .055 : 0);
  wall.day = day;
  if (wall.ready && seen && document.visibilityState === "visible") {
    const t = performance.now();
    wall.draw();
    // A computer without a graphics chip draws this in software: use fewer pixels, then hold still.
    if (++frames < 40 && performance.now() - t + (dt > 45 ? 20 : 0) > 24 && ++slow % 6 === 0) wall.scale = Math.max(.4, wall.scale * .7);
    else if (frames >= 40 && slow < 6) slow = 0;
  }
  const d = scrollY - night.offsetTop;
  if (moving() && d > -H && d < H) rows.forEach((r, i) => { r.style.transform = `translateX(${(i % 2 ? -1 : 1) * d * .09}px)`; });
  bar.dataset.on = themeAt(16);
  dock.dataset.on = themeAt(H - 40);
  let here = 0;
  places.forEach((s, i) => { if (s.getBoundingClientRect().top < H * .5) here = i; });
  tabs.forEach((a, i) => i === here ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));
  requestAnimationFrame(frame);
}
function motion() { root.classList.toggle("motion", !calm.matches); if (calm.matches) for (const el of [hero, scene, ...wins, ...caps, ...rows]) el.removeAttribute("style"); shown = -1; }
calm.addEventListener("change", motion);
motion();
startWall().catch(() => {}).finally(() => requestAnimationFrame(frame));

/* ---------- the pointer: light, dock, icons ---------- */
const near = (el, x, py, reach) => { const r = el.getBoundingClientRect(); return Math.max(0, 1 - Math.hypot(x - r.left - r.width / 2, py - r.top - r.height / 2) / reach); };
if (fine.matches) {
  addEventListener("pointermove", e => {
    if (!moving()) return;
    const a = -Math.PI / 2 - .29 + (e.clientX / innerWidth - .5) * 1.5;
    aim = [Math.cos(a), Math.sin(a)];
  }, { passive: true });
  dock.addEventListener("pointermove", e => { if (moving()) for (const a of tabs) { const r = a.getBoundingClientRect(), t = Math.max(0, 1 - Math.abs(e.clientX - r.left - r.width / 2) / 130); a.style.setProperty("--grow", (t * t * (3 - 2 * t)).toFixed(3)); } });
  dock.addEventListener("pointerleave", () => tabs.forEach(a => a.style.setProperty("--grow", 0)));
}
{
  const names = ["dolphin ar-look ar-tips ar-shield gwenview konsole ar-games kcalc okular ar-chip kdeconnect timeshift",
    "ar-mail systemsettings ar-windows-apps haruna spectacle ar-creative plasmadiscover kate ar-lock ar-launchpad printer",
    "ar-tips ark ar-dev utilities-system-monitor ar-access ar-install printer dolphin gwenview ar-shield"];
  rows.forEach((r, i) => { for (const n of names[i].split(" ")) { const im = new Image(144, 144); im.src = `/img/icons/${n}.webp`; im.alt = ""; im.loading = "lazy"; r.append(im); } });
  const all = $$(".icons img");
  if (fine.matches) {
    $(".icons").addEventListener("pointermove", e => { if (moving()) for (const im of all) { const t = near(im, e.clientX, e.clientY, 330); im.style.setProperty("--near", (t * t).toFixed(3)); } });
    $(".icons").addEventListener("pointerleave", () => all.forEach(im => im.style.setProperty("--near", 0)));
  }
}

/* ---------- dock or taskbar ---------- */
{
  const box = $(".compare"), range = $("input", box);
  const set = () => box.style.setProperty("--x", range.value + "%");
  range.addEventListener("input", set);
  set();
}

/* ---------- setup.exe ---------- */
{
  const file = $(".file"), box = $("#exe"), done = $(".done", box), hint = $(".hint");
  let tap = 0;
  const open = on => { box.hidden = !on; file.setAttribute("aria-expanded", on); hint.hidden = on; done.textContent = ""; if (on) $("input", box).focus({ preventScroll: true }); else file.focus({ preventScroll: true }); };
  file.addEventListener("click", e => { const twice = e.timeStamp - tap < 600; tap = e.timeStamp; if (e.detail === 0 || twice || !fine.matches) open(true); });
  $$(".close", box).forEach(b => b.addEventListener("click", () => open(false)));
  box.addEventListener("keydown", e => { if (e.key === "Escape") open(false); });
  box.addEventListener("submit", e => { e.preventDefault(); done.textContent = `This is only a web page. On AR OS, setup.exe would now start with ${new FormData(box).get("how")}.`; });
}

/* ---------- clock and download ---------- */
{
  const clock = $("#clock"), tick = () => {
    const d = new Date(), part = o => d.toLocaleDateString("en-GB", o);
    clock.textContent = `${part({ weekday: "short" })} ${d.getDate()} ${part({ month: "short" })}  ${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
    setTimeout(tick, 60000 - d % 60000);
  };
  tick();
}
// 2. Once a release with an ISO is on GitHub, link straight to it. Until then the page says that it is not out yet.
fetch("https://api.github.com/repos/KingAR1000/AR-OS/releases?per_page=20").then(r => r.ok ? r.json() : []).then(list => {
  // Not "latest", because GitHub leaves out anything marked as a pre-release there.
  const rel = list.find(r => r.assets.some(a => a.name.endsWith("amd64.iso")));
  const find = end => rel?.assets.find(a => a.name.endsWith(end)), iso = find("amd64.iso");
  if (!iso) return;
  document.getElementById("release").textContent = `${rel.name || rel.tag_name}, for 64-bit Intel and AMD computers. ${(iso.size / 1e9).toFixed(1)} GB.`;
  document.getElementById("version").textContent = `AR OS ${rel.tag_name.replace(/^v/, "")}`;
  const get = document.getElementById("get");
  get.href = iso.browser_download_url;
  get.textContent = "Download the ISO";
  const sum = find("amd64.iso.sha256");
  if (sum) Object.assign(document.getElementById("sum"), { href: sum.browser_download_url, hidden: false });
}).catch(() => {});
