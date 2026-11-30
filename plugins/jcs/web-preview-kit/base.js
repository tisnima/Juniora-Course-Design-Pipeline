// Shared helpers for Juniora web-preview pages. DATA and BOT_SVG are injected by `jcs wp build`.
// Ported from english-in-technology/tools/wp (2026-11-30).
// Rule: audio plays only from the speaker/turtle buttons, or when the learner moves to a new item.
// Answer options, chips and keys never play sound (except the short right/wrong tones).
const $ = (s, r = document) => r.querySelector(s);
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const SPEAKER = '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z"/></svg>';
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// --- audio (AI voice clips embedded as data URIs in DATA.audio) ---
let current = null, currentBtn = null;
function stopAudio() {
  if (current) { current.pause(); current = null; }
  if (currentBtn) { currentBtn.classList.remove("playing"); currentBtn = null; }
}
function play(key, btn) {
  const src = DATA.audio && DATA.audio[key];
  stopAudio();
  if (!src) return Promise.resolve();
  const a = new Audio(src); current = a; currentBtn = btn || null;
  btn && btn.classList.add("playing");
  return new Promise(res => {
    a.onended = a.onerror = () => { btn && btn.classList.remove("playing"); res(); };
    a.play().catch(() => { btn && btn.classList.remove("playing"); res(); });
  });
}
// speaker button; slow=true adds a turtle button for the slow clip (key + "_s")
function soundBtn(key, slow, big) {
  const box = el("span", "sbox" + (big ? " big" : ""));
  const b = el("button", "sound", SPEAKER); b.title = "پخش"; b.type = "button";
  b.onclick = e => { e.stopPropagation(); play(key, b); };
  box.appendChild(b);
  if (slow && DATA.audio[key + "_s"]) {
    const t = el("button", "sound", '<span class="tt">🐢</span>'); t.title = "پخش آهسته"; t.type = "button";
    t.onclick = e => { e.stopPropagation(); play(key + "_s", t); };
    box.appendChild(t);
  }
  return box;
}

// --- correct / wrong sounds (Web Audio) ---
let ctx;
function tone(ok) {
  try {
    ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
    (ok ? [523, 659, 784] : [300, 220]).forEach((f, i) => {
      const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + i * 0.11;
      o.frequency.value = f; g.gain.setValueAtTime(0.15, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.22);
      o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + 0.22);
    });
  } catch (e) {}
}

// --- narrator: Hoosha with a speech bubble ---
function narrator(parent, html) {
  const n = el("div", "narrator");
  n.append(el("div", "bot", BOT_SVG), el("div", "bubble", html));
  parent.appendChild(n);
  return n.lastChild;
}
function progress(parent) { const b = el("div", "progress", "<i></i>"); parent.appendChild(b); return b; }
function setProgress(bar, done, total) { bar.firstElementChild.style.width = (100 * done / total) + "%"; }
function shake(node) { node.classList.remove("shake"); void node.offsetWidth; node.classList.add("shake"); }
// feedback box with an optional "next" button
function feedback(fb, ok, html, nextLabel, onNext) {
  fb.className = "feedback " + (ok ? "ok" : "bad");
  fb.innerHTML = html;
  if (nextLabel) { const b = el("button", "btn", nextLabel); b.onclick = onNext; fb.appendChild(b); }
}
// end screen that replaces the whole app
function doneScreen(app, msg) {
  stopAudio(); tone(true);
  app.innerHTML = "";
  const d = el("div", "done-box pop", `<div class="big">🎉</div><h3>${msg || "آفرین!"}</h3>`);
  const again = el("button", "btn ghost", "دوباره از اول");
  again.onclick = () => location.reload();
  d.appendChild(again); app.appendChild(d);
}
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
