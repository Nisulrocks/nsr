// "Make it yours": the settings, and the small model of the desktop that follows them. The rules are in look.js.
"use strict";
{
  const root = document.getElementById("yours"), one = s => root.querySelector(s), all = s => [...root.querySelectorAll(s)];
  const stage = one(".stage"), walls = all(".wall"), folders = all(".folder"), dock = one(".mdock"), lock = one(".lock"), shared = one(".shared");
  const page = id => document.getElementById("p-" + id);
  const make = (tag, props, ...inside) => { const e = Object.assign(document.createElement(tag), props); e.append(...inside); return e; };
  const glide = matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth";
  const css = c => `rgb(${c.join(" ")})`, copy = l => JSON.parse(JSON.stringify(l));

  let look = copy(Look.BUILT_IN[0]), art = Look.BUILT_IN[2].wall.art, line = "", chosen = folders[0], accent = look.accent, hue = Look.lch(accent)[2], on = false;
  // What somebody chose for one folder belongs to that folder, not to the look.
  const dress = new Map(folders.map(f => [f, { color: null, symbol: null }]));
  const symbolAt = name => Look.SYMBOLS.findIndex(s => s[0] === name), colorAt = name => Look.COLORS.findIndex(c => c[0] === name);
  dress.set(folders[0], { color: colorAt("Teal"), symbol: symbolAt("Travel") });
  dress.set(folders[1], { color: colorAt("Purple"), symbol: symbolAt("Code") });

  // ---- Wallpapers ----

  const FILES = ["rocks", "rocks-light", "tide", "ember", "slate"], loaded = new Map();
  const picture = name => {
    if (!loaded.has(name)) loaded.set(name, new Promise((good, bad) => { const i = new Image(); i.onload = () => good(i); i.onerror = bad; i.src = `img/${name}.webp`; }));
    return loaded.get(name);
  };
  const artOf = l => l.wall.kind === "own" ? l.wall.art : l.wall.kind === "keep" ? Look.named(l.name) : null;
  const fileOf = (l, dark) => FILES[l.wall.kind === "ours" ? l.wall.at : dark ? 0 : 1];

  /** Fill this canvas with the wallpaper of a look. */
  async function cover(canvas, l, dark) {
    const c = canvas.getContext("2d", { willReadFrequently: canvas.width < 100 }), { width: w, height: h } = canvas, own = artOf(l);
    c.imageSmoothingQuality = "high";
    if (!own) {
      const p = await picture(fileOf(l, dark)), z = Math.max(w / p.width, h / p.height);
      c.drawImage(p, (w - p.width * z) / 2, (h - p.height * z) / 2, p.width * z, p.height * z);
      return;
    }
    const small = Math.max(1, Math.ceil(480 / w)), drawn = Look.draw(own, w * small, h * small, dark);
    if (drawn) return void c.drawImage(drawn, 0, 0, w, h);
    const g = c.createLinearGradient(0, 0, w * .3, h);
    for (const t of [0, .5, 1]) g.addColorStop(t, css(Look.rgb([(dark ? .3 : .8) + .2 * t * (dark ? 1 : .6), dark ? .16 : .08, Look.wheel(own.from + own.way * t)])));
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);
  }

  const matched = new Map();
  async function accentOf(l) {
    if (l.accent !== "match") return l.accent;
    const key = JSON.stringify(artOf(l) || fileOf(l, true));
    if (!matched.has(key)) {
      const small = make("canvas", { width: 96, height: 54 });
      await cover(small, l, true);
      matched.set(key, Look.usable(Look.accentOf(small.getContext("2d").getImageData(0, 0, 96, 54).data)));
    }
    return matched.get(key);
  }

  let front = 0, hangs = "";
  /** `drag`: a colour is being moved. Half as fine until it rests, and no fade. */
  async function hang(drag, rest) {
    const own = artOf(look), key = JSON.stringify(own ? [own, look.dark, !!drag] : fileOf(look, look.dark)), quick = drag || rest;
    if (key === hangs) return;
    hangs = key;
    const next = walls[quick ? front : 1 - front], box = stage.getBoundingClientRect(), w = Math.round(Math.min(1600, box.width * Math.min(devicePixelRatio || 1, 2)) / (drag ? 2 : 1));
    next.width = w;
    next.height = Math.round(w * box.height / box.width);
    await cover(next, look, look.dark);
    if (key !== hangs || quick) return;
    front = 1 - front;
    walls.forEach((c, i) => c.classList.toggle("front", i === front));
  }

  /** The small desktop to choose a look by, drawn as NSR draws it. */
  function small(canvas, l, accent) {
    const c = canvas.getContext("2d"), W = canvas.width, u = canvas.height / 1000, wide = W / u, night = [24, 24, 30], day = [248, 248, 251], [plate, ink] = l.dark ? [night, day] : [day, night], see = [.42, .68, .9][l.glass];
    const round = (x, y, w, h, r, color, a) => { c.fillStyle = `rgb(${color.join(" ")} / ${a})`; c.beginPath(); c.roundRect(x * u, y * u, w * u, h * u, r * u); c.fill(); };
    round(0, 0, wide, 44, 0, plate, see * .6);
    const x = l.side === 1 ? 330 : 190, y = 170, ww = wide * .5, wh = 560, solid = l.dark ? [36, 36, 42] : [252, 252, 254];
    round(x, y, ww, wh, 34, solid, l.glass ? .97 : .9);
    for (let i = 0; i < 3; i++) round(x + ww - 122 + i * 38, y + 32, 16, 16, 8, accent, 1);
    const [, deep, bright, tone] = Look.plainTones(l.folders === "blue" ? null : l.folders === "accent" ? accent : l.folders);
    for (let i = 0; i < 6; i++) {
      const fx = x + 50 + i % 3 * (ww - 230) / 2, fy = y + 100 + Math.floor(i / 3) * 170;
      round(fx, fy, 62, 40, 14, deep, 1);
      round(fx, fy + 14, 130, 86, 16, deep, 1);
      round(fx, fy + 26, 130, 78, 16, bright.map((v, k) => v + tone[k] >> 1), 1);
    }
    round(x + ww - 190, y + wh - 82, 154, 50, 25, accent, 1);
    const right = l.side === 2 ? wide - 420 : wide - 320;
    round(right, 90, 280, 150, 34, plate, see);
    round(right + 34, 124, 150, 44, 12, ink, .9);
    round(right, 262, 280, 250, 34, plate, see);
    for (let i = 0; i < 20; i++) round(right + 34 + i % 5 * 46, 300 + Math.floor(i / 5) * 46, 26, 26, 13, i === 9 ? accent : ink, i === 9 ? 1 : .38);
    const icon = 72 * l.size / 52, icons = [accent, [255, 149, 0], [52, 199, 89], [90, 200, 250], [175, 82, 222], [255, 69, 58], [142, 142, 147]], long = icons.length * (icon + 18) + 18;
    const [dx, dy, dw, dh] = l.side === 0 ? [(wide - long) / 2, 946 - icon, long, icon + 36] : [l.side === 1 ? 18 : wide - icon - 54, (1044 - long) / 2, icon + 36, long];
    round(dx, dy, dw, dh, 38, plate, see);
    icons.forEach((color, i) => { const a = 18 + i * (icon + 18); round(l.side ? dx + 18 : dx + a, l.side ? dy + a : dy + 18, icon, icon, icon * .26, color, 1); });
  }

  // ---- Put it on ----

  const tell = []; // every control shows what is chosen
  const same = l => ["dark", "wall", "accent", "glass", "folders", "size", "magnify", "side", "face"].every(k => JSON.stringify(l[k]) === JSON.stringify(look[k]));
  const kinds = () => look.widgets ? look.widgets.map(w => w[0]) : [1, 3, 4, 5];
  let turn = 0, asked = 0, due = 0, later = 0;

  async function wear(drag, rest) {
    const mine = ++turn;
    for (const t of tell) t();
    if (!on) return;
    hang(drag, rest).catch(() => {});
    if (drag && performance.now() - asked < 120) return;
    asked = performance.now();
    const c = await accentOf(look).catch(() => look.accent === "match" ? accent : look.accent);
    if (mine !== turn) return;
    accent = c;
    Object.assign(stage.dataset, { dark: +look.dark, glass: look.glass, side: look.side });
    root.style.setProperty("--accent", css(c));
    root.style.setProperty("--on", css(Look.wordsOn(c)));
    stage.style.setProperty("--d", look.size);
    dress.forEach((d, f) => { f.firstChild.innerHTML = Look.folder(f.dataset.kind, d.color, d.symbol, look.folders === "blue" ? null : look.folders === "accent" ? c : look.folders); });
    const shown = kinds();
    for (const w of all("[data-w]")) { const at = shown.indexOf(+w.dataset.w); w.hidden = at < 0; w.style.order = at; }
    // The rock of this section takes the colour too. Dark yellow is olive, so yellow stays a warm brown.
    let [, s, h] = Look.lch(c);
    s = Math.min(s / .17, 1.1);
    if (h > 62 && h < 128) h = 62;
    for (const [name, l, k] of [["rim", .8, .12], ["crest", .52, .19], ["mid", .34, .13], ["deep", .17, .055]]) root.style.setProperty("--" + name, css(Look.rgb([l, k * s, h])));
    for (const t of tell) t();
  }
  const set = (changes, drag) => {
    Object.assign(look, changes);
    clearTimeout(later);
    if (!drag) return void wear();
    later = setTimeout(() => wear(false, true), 180);
    due = due || requestAnimationFrame(() => { due = 0; wear(true); });
  };

  // ---- Controls ----

  const group = (where, title, ...inside) => { const e = make("div", { className: "group" }, ...(title ? [make("h3", {}, ...[title].flat())] : []), ...inside); page(where).append(e); return e; };
  let names = 0;
  const choose = (cls, label, items, is, pick) => {
    const name = "y" + names++, box = make("div", { className: cls, role: "radiogroup" });
    box.setAttribute("aria-label", label);
    for (const [value, title, ...show] of items) {
      const input = make("input", { type: "radio", name, className: "pick" }), e = make("label", { title: show.length ? title : "" }, input, ...(show.length ? show : [title]));
      if (show.length) input.setAttribute("aria-label", title);
      input.addEventListener("change", () => pick(value));
      tell.push(() => { input.checked = is(value); e.classList.toggle("on", input.checked); });
      box.append(e);
    }
    return box;
  };
  const toggle = (title, what, is, pick) => {
    const input = make("input", { type: "checkbox", className: "pick" }), e = make("label", { className: "toggle" }, make("span", {}, title, ...(what ? [make("small", { textContent: what })] : [])), input, make("i"));
    input.addEventListener("change", () => pick(input.checked));
    tell.push(() => { input.checked = is(); });
    return e;
  };
  const slider = (title, min, max, step, get, pick, tones) => {
    const input = make("input", { type: "range", className: tones ? "knob strip" : "knob", min, max, step }), e = make("label", { className: "slider" }, title, input);
    if (tones) input.style.setProperty("--strip", `linear-gradient(90deg, ${tones.map(css).join(", ")})`);
    input.addEventListener("input", () => pick(+input.value));
    tell.push(() => { if (document.activeElement !== input || +input.value !== get()) input.value = get(); input.style.setProperty("--v", (input.value - min) / (max - min)); });
    return e;
  };
  const dot = (c, mark = "") => { const e = make("i", { className: "dot", textContent: mark }); if (c) e.style.background = css(c); return e; };

  // Looks
  const tiles = Look.BUILT_IN.map(l => [l, l.name, make("canvas", { width: 216, height: 135 }), make("span", { textContent: l.name })]);
  group("looks", "", choose("tiles", "Looks", tiles, same, l => { look = { ...copy(l), widgets: look.widgets }; art = artOf(l) || art; wear(); }));
  group("looks", "", make("p", { textContent: "A look changes everything at once: wallpaper, colours, glass, folders, Dock and lock screen. Start with one and go on from there." }));

  // Colours
  const ACCENTS = [["Blue", [10, 132, 255]], ["Purple", [191, 90, 242]], ["Pink", [255, 55, 135]], ["Red", [255, 69, 58]], ["Orange", [255, 149, 0]], ["Yellow", [237, 184, 0]], ["Green", [48, 184, 82]], ["Graphite", [122, 122, 130]]];
  const equal = (a, b) => String(a) === String(b);
  group("colours", "", choose("switch", "Light or dark", [[true, "Dark"], [false, "Light"]], v => look.dark === v, v => set({ dark: v })));
  group("colours", "Accent colour", choose("dots", "Accent colour", ACCENTS.map(([n, c]) => [c, n, dot(c)]), c => equal(look.accent, c), c => { hue = Look.lch(c)[2]; set({ accent: c }); }),
    slider("Any other colour", 0, 360, 1, () => Math.round(hue), v => { hue = v; set({ accent: Look.usable(Look.paint(v)) }); }, Array.from({ length: 13 }, (_, i) => Look.paint(i * 30))),
    toggle("Match the wallpaper", "Takes the strongest colour of the picture.", () => look.accent === "match", v => set({ accent: v ? "match" : accent })));

  // Folders
  const others = Look.COLORS.map((c, i) => [i, c[0]]).filter(c => c[1] !== "Blue");
  const follow = make("i", { className: "dot follow-accent" });
  group("folders", "All folders", choose("dots", "Colour of all folders", [["blue", "Blue", dot(Look.swatch(colorAt("Blue")))], ["accent", "Accent colour", follow], ...others.map(([i, n]) => [Look.swatch(i), n, dot(Look.swatch(i))])], c => equal(look.folders, c), c => set({ folders: c })));
  const which = make("span"), only = d => { Object.assign(dress.get(chosen), d); wear(); };
  tell.push(() => { which.textContent = `Only “${chosen.innerText.trim()}”`; folders.forEach(f => f.classList.toggle("chosen", f === chosen && !page("folders").hidden)); });
  const drawing = d => { const e = make("i", { className: "drawing" }); e.innerHTML = d ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d.replaceAll('"C"', '"currentColor"')}</svg>` : ""; return e; };
  group("folders", which, choose("dots", "Colour of this folder", [[null, "As the others", dot(null, "–")], ...Look.COLORS.map((c, i) => [i, c[0], dot(Look.swatch(i))])], i => dress.get(chosen).color === i, i => only({ color: i })),
    choose("drawings", "Symbol of this folder", [[null, "No symbol", drawing("")], ...Look.SYMBOLS.map((s, i) => [i, s[0], drawing(s[1])])], i => dress.get(chosen).symbol === i, i => only({ symbol: i })));
  const open = id => { for (const t of all("[role=tab]")) { const is = t.id === "t-" + id; t.setAttribute("aria-selected", is); t.tabIndex = is ? 0 : -1; page(t.id.slice(2)).hidden = !is; } lock.hidden = id !== "lock"; stage.classList.toggle("locked", id === "lock"); for (const t of tell) t(); };
  for (const f of folders) f.addEventListener("click", () => { chosen = f; open("folders"); page("folders").lastChild.scrollIntoView({ block: "nearest", behavior: glide }); });

  // Wallpaper
  const bring = make("div", { className: "row" }), word = make("input", { type: "text", maxLength: 40, placeholder: "Your name, or any word", autocomplete: "off", spellcheck: false });
  word.setAttribute("aria-label", "Your name, or any word");
  const own = (a, drag) => { art = a; set({ wall: { kind: "own", art: a } }, drag); };
  word.addEventListener("input", () => own(Look.named(word.value)));
  const another = make("button", { type: "button", textContent: "Another one" });
  another.addEventListener("click", () => own(Look.again(art)));
  bring.append(word, another);
  const thumb = name => { const i = make("img", { src: `img/${name}.webp`, alt: "", loading: "lazy", width: 96, height: 60 }); return i; };
  group("wallpaper", "", choose("walls", "Wallpapers", [[{ kind: "pair" }, "Rocks", thumb("rocks"), make("span", { textContent: "Rocks" })], ...[2, 3, 4].map(i => [{ kind: "ours", at: i }, Look.WALLS[i], thumb(FILES[i]), make("span", { textContent: Look.WALLS[i] })])], w => JSON.stringify(look.wall) === JSON.stringify(w), w => set({ wall: w })));
  const around = Array.from({ length: 13 }, (_, i) => Look.rgb([.68, .17, Look.wheel(i / 12 * 255)]));
  group("wallpaper", "Made for you", bring, make("p", { textContent: "The same word gives the same picture in NSR 1, light and dark." }),
    slider("From this colour", 0, 255, 1, () => Math.round(Look.places(art)[0]), v => own(Look.between(v, Look.places(art)[1], art.shape), true), around),
    slider("To this colour", 0, 255, 1, () => Math.round(Look.places(art)[1]), v => own(Look.between(Look.places(art)[0], v, art.shape), true), around));

  // Glass, Dock, widgets
  const two = (a, b) => [a, make("span", {}, make("b", { textContent: a }), make("small", { textContent: b }))];
  group("glass", "", choose("lines", "Glass", [[0, ...two("Clear", "Lets the most through")], [1, ...two("Tinted", "Darker or lighter glass, easier to read")], [2, ...two("Frosted", "Blurred, without bent light")]], g => look.glass === g, g => set({ glass: g })));
  group("dock", "Place on the screen", choose("switch", "Place on the screen", [[1, "Left"], [0, "Bottom"], [2, "Right"]], s => look.side === s, s => set({ side: s })));
  group("dock", "", slider("Size", 36, 64, 2, () => look.size, v => set({ size: v })), toggle("Magnification", "Icons grow under the pointer.", () => look.magnify, v => set({ magnify: v })));
  // Which one, its name, its size as the desktop counts, and how many rows it takes.
  const WIDGETS = [[1, "Clock", 1, 1], [2, "Clock with hands", 0, 1], [3, "Calendar", 3, 2], [4, "Processor, memory and disk", 1, 1], [5, "To Do", 1, 1]];
  group("widgets", "", ...WIDGETS.map(([kind, title]) => toggle(title, "", () => kinds().includes(kind), v => {
    const now = kinds(), next = WIDGETS.filter(w => w[0] === kind ? v : now.includes(w[0]));
    let row = 0;
    set({ widgets: next.map(([k, , size, rows]) => { const w = [k, size, 0, row]; row += rows; return w; }) });
  })));

  // Lock screen
  const FACES = ["Light", "Bold", "Stacked", "Rounded"], faces = FACES.map((n, i) => { const e = make("i", { className: "face" }); e.dataset.face = i; return e; });
  const words = make("input", { type: "text", maxLength: 60, placeholder: "Your own line below the clock", autocomplete: "off", spellcheck: false });
  words.setAttribute("aria-label", "Your own line below the clock");
  words.addEventListener("input", () => { line = words.value; one(".line").textContent = line; });
  group("lock", "Clock", choose("tiles two", "Clock of the lock screen", FACES.map((n, i) => [i, n, faces[i], make("span", { textContent: n })]), i => look.face === i, i => set({ face: i })));
  group("lock", "Your own line", words, make("p", { textContent: "For example how to reach you if somebody finds the computer." }));
  lock.addEventListener("click", () => open("looks"));

  const tabs = all("[role=tab]");
  tabs.forEach((t, i) => {
    t.addEventListener("click", () => open(t.id.slice(2)));
    t.addEventListener("keydown", e => {
      const by = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 4, ArrowUp: -4 }[e.key];
      if (!by) return;
      e.preventDefault();
      const next = tabs[(i + by + tabs.length) % tabs.length];
      next.focus();
      open(next.id.slice(2));
    });
  });

  // ---- The model moves ----

  const two0 = n => String(n).padStart(2, "0");
  let today = "";
  function tick() {
    const now = new Date(), h = now.getHours(), m = now.getMinutes(), time = `${two0(h)}:${two0(m)}`, day = now.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" }).replace(",", "");
    one(".time").textContent = one(".when").textContent = time;
    for (const f of [lock.firstChild, ...faces]) f.replaceChildren(...(f.dataset.face === "2" ? [make("b", { textContent: two0(h) }), make("b", { textContent: two0(m) })] : [time]));
    for (const d of all(".date")) d.textContent = day;
    one(".h").style.transform = `rotate(${h % 12 * 30 + m / 2}deg)`;
    one(".m").style.transform = `rotate(${m * 6}deg)`;
    if (today === day) return;
    today = day;
    const first = new Date(now.getFullYear(), now.getMonth(), 1), days = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate();
    one(".cal").replaceChildren(make("b", { textContent: now.toLocaleDateString("en-GB", { month: "long" }) }), ...[..."MTWTFSS"].map(d => make("i", { textContent: d })), ...Array.from({ length: (first.getDay() + 6) % 7 }, () => make("span")),
      ...Array.from({ length: days }, (_, i) => make("span", { textContent: i + 1, className: i + 1 === now.getDate() ? "today" : "" })));
  }
  tell.push(() => { lock.firstChild.dataset.face = look.face; if (today) tick(); });
  setInterval(tick, 10000);

  const icons = [...dock.children];
  dock.addEventListener("pointermove", e => {
    if (!look.magnify || e.pointerType === "touch") return;
    // Measured at rest, or the icons would run away from the pointer.
    const box = dock.getBoundingClientRect(), up = look.side > 0, long = up ? box.height : box.width, step = long / icons.length, at = (up ? e.clientY - box.top : e.clientX - box.left) / step - .5;
    icons.forEach((icon, i) => { const d = Math.abs(i - at) / 2.4; icon.style.setProperty("--g", d < 1 ? 1 + .4 * (1 + Math.cos(Math.PI * d)) / 2 : 1); });
  });
  dock.addEventListener("pointerleave", () => icons.forEach(i => i.style.removeProperty("--g")));

  // ---- Take it along ----

  const called = document.getElementById("called"), copied = document.getElementById("copy");
  copied.addEventListener("click", async () => {
    const link = location.origin + location.pathname + "#look=" + Look.write({ ...look, name: called.value });
    let said = "Copied";
    try { await navigator.clipboard.writeText(link); } catch { history.replaceState(null, "", link); said = "Copy it from the address bar"; }
    copied.textContent = said;
    setTimeout(() => { copied.textContent = "Copy link"; }, 2500);
  });

  function start() {
    if (on) return;
    on = true;
    wear();
    for (const [l, , canvas] of tiles) Promise.all([cover(canvas, l, l.dark), accentOf(l)]).then(([, c]) => small(canvas, l, c)).catch(() => {});
  }

  /** Somebody opened a link, or the code on a shared picture. */
  function given(first) {
    const code = location.hash.match(/^#look=(.+)$/);
    if (!code) return;
    const l = Look.read(code[1]);
    if (l) {
      look = l;
      art = artOf(l) || art;
      if (l.accent !== "match") hue = Look.lch(l.accent)[2];
      called.value = l.name;
    }
    shared.textContent = l ? `“${l.name}” is on. Somebody shared this look with you.` : "This link does not hold a whole look. Copy all of it and open it again.";
    shared.hidden = false;
    start();
    wear();
    // At first the page still grows while its pictures and letters arrive, so go there again when all is in.
    const go = () => root.scrollIntoView({ behavior: first === true ? "instant" : glide });
    go();
    if (first === true && document.readyState !== "complete") {
      let moved = false;
      for (const e of ["wheel", "touchstart", "keydown"]) addEventListener(e, () => { moved = true; }, { once: true, passive: true });
      addEventListener("load", () => requestAnimationFrame(() => { if (!moved) go(); }));
    }
  }

  one(".try").hidden = one(".take").hidden = false;
  tick();
  wear();
  new IntersectionObserver((seen, me) => { if (seen.some(s => s.isIntersecting)) { me.disconnect(); start(); } }, { rootMargin: "120% 0px" }).observe(root);
  addEventListener("hashchange", () => given());
  given(true);
}
