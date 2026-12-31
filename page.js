// The clock, the light picture, the desktop taken apart, the two films, the race in real time, and the glass.
"use strict";
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;

{
  const clock = document.getElementById("clock");
  const tell = () => {
    const now = new Date();
    clock.dateTime = now.toISOString();
    clock.textContent = now.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }).replace(",", "") + "  " + now.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  };
  tell();
  setInterval(tell, 10000);
}

{
  // The light picture opens over the dark one only when it is there, or there would be nothing to see opening.
  const light = document.getElementById("light"), day = document.querySelector(".day"), shot = day.parentElement;
  light.addEventListener("change", () => {
    if (day.complete && day.naturalWidth) return;
    shot.classList.add("waits");
    day.decode().catch(() => {}).then(() => shot.classList.remove("waits"));
  });

}

// The desktop comes apart while the page scrolls past it. Who takes the slider decides alone, until it is out of sight.
{
  const slide = document.getElementById("apart"), sheets = document.querySelector(".apart"), peel = document.querySelector(".peel"), pin = document.querySelector(".pin"), say = document.querySelector(".say");
  let now = still ? .8 : 0, want = now, mine = false, busy = false, last = 0, top = 0;
  const show = () => { sheets.style.setProperty("--a", now.toFixed(4)); slide.style.setProperty("--v", now); if (!mine) slide.value = now * 100; };
  const step = time => {
    const part = 1 - Math.exp(-Math.min(Math.max(time - last, 0), 60) / 90);
    last = time;
    now = Math.abs(want - now) < .0008 ? want : now + (want - now) * part;
    show();
    if (now === want) busy = false; else requestAnimationFrame(step);
  };
  const go = () => { if (!busy && now !== want) { busy = true; last = performance.now(); requestAnimationFrame(step); } };
  const look = () => {
    const box = peel.getBoundingClientRect();
    if (box.bottom < 0 || box.top > innerHeight) { mine = false; return; }
    if (mine) return;
    // Whole for a moment, then apart, then a rest to look at it.
    const t = Math.min(Math.max(((top - box.top) / (box.height - pin.offsetHeight) - .06) / .72, 0), 1);
    want = t * t * (3 - 2 * t);
    go();
  };
  const measure = () => {
    // The words stay beside it where there is room, else they scroll away and only the picture stays.
    const room = innerHeight - 96, all = pin.offsetHeight, words = say.offsetHeight;
    top = all + 24 < room ? (room - all) / 2 : Math.max(12, (room - all + words) / 2) - words;
    pin.style.top = top + "px";
    peel.style.height = pin.offsetHeight + innerHeight * .95 + "px";
    look();
  };
  slide.parentElement.hidden = false;
  slide.addEventListener("input", () => { mine = true; want = slide.value / 100; if (still) { now = want; show(); } else go(); });
  if (!still) {
    peel.classList.add("moves");
    measure();
    addEventListener("scroll", look, { passive: true });
    let wide = innerWidth;
    // On phones the height changes with the address bar all the time; only a new width counts there.
    addEventListener("resize", () => { if (innerWidth !== wide || matchMedia("(hover: hover)").matches) { wide = innerWidth; measure(); } });
  }
  show();
}

{
  const films = [...document.querySelectorAll("#pair video")], play = document.getElementById("play");
  play.hidden = false;
  play.addEventListener("click", async () => {
    play.disabled = true;
    for (const f of films) { f.preload = "auto"; f.currentTime = 0; }
    await Promise.all(films.map(f => f.readyState > 3 ? 0 : new Promise(r => { f.addEventListener("canplaythrough", r, { once: true }); f.addEventListener("error", r, { once: true }); f.load(); })));
    await Promise.allSettled(films.map(f => f.play()));
    play.disabled = false;
    play.textContent = "Play again";
  });
}

{
  const race = document.getElementById("race"), run = document.getElementById("run");
  const times = [...race.querySelectorAll("dd")].map(e => [e, +e.dataset.t]);
  if (!still) run.hidden = false;
  run.addEventListener("click", () => {
    run.disabled = true;
    race.classList.remove("runs");
    void race.offsetWidth; // so that the bars start anew
    race.classList.add("runs");
    const begin = performance.now();
    const step = now => {
      const t = (now - begin) / 1000;
      for (const [e, end] of times) e.textContent = Math.min(Math.max(t, 0), end).toFixed(1) + " s";
      if (t < 8.1) requestAnimationFrame(step);
      else { race.classList.remove("runs"); run.disabled = false; run.textContent = "Run it again"; }
    };
    requestAnimationFrame(step);
  });
}

// The glass bends the wallpaper and the words behind it, like the glass on the desktop. Without
// WebGL the style sheet shows a simpler one.
{
  const hero = document.getElementById("top"), canvas = hero.querySelector("canvas"), glass = hero.querySelector(".glass"), edge = document.querySelector(".edge");
  const gl = canvas.getContext("webgl", { alpha: false, antialias: false, powerPreference: "low-power" });
  let dx = 0, dy = 0, waiting = false, ready = false;

  const place = () => { glass.style.transform = `translate(${dx}px, ${dy}px)`; };
  const keep = () => {
    const h = hero.getBoundingClientRect(), g = glass.getBoundingClientRect(), m = 10;
    dx += Math.max(0, h.left + m - g.left) - Math.max(0, g.right - h.right + m);
    dy += Math.max(0, h.top + 40 - g.top) - Math.max(0, g.bottom - h.bottom + .63 * edge.clientHeight + m); // the next fold lies over the rest
  };
  const move = (x, y) => { dx = x; dy = y; place(); keep(); place(); paint(); };

  const FRAGMENT = `precision highp float;
  uniform sampler2D t; uniform vec2 R, C, B; uniform float r, s;
  float sd(vec2 p) { vec2 q = abs(p) - B + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
  vec3 at(vec2 f) { return texture2D(t, clamp(f / R, .001, .999)).rgb; }
  void main() {
    vec2 f = vec2(gl_FragCoord.x, R.y - gl_FragCoord.y), p = f - C;
    float d = sd(p);
    vec3 plain = at(f) * (1. - .42 * exp(-max(sd(p - vec2(0., 16. * s)), 0.) / (26. * s)));
    if (d > 1.) { gl_FragColor = vec4(plain, 1.); return; }
    vec2 n = normalize(vec2(sd(p + vec2(1., 0.)) - sd(p - vec2(1., 0.)), sd(p + vec2(0., 1.)) - sd(p - vec2(0., 1.))) + 1e-5);
    float w = min(B.y * .62, 40. * s), e = clamp(-d / w, 0., 1.), k = pow(1. - e, 2.1) * w * 1.5;
    vec2 q = C + p * .955;
    vec3 c = vec3(at(q - n * k * .90).r, at(q - n * k).g, at(q - n * k * 1.10).b);
    c = mix(c, vec3(.03, .035, .14), .15) + .035;
    float l = dot(n, normalize(vec2(-.55, -.83)));
    c += pow(max(l, 0.), 2.) * pow(1. - e, 3.) * .34 + pow(max(-l, 0.), 2.) * pow(1. - e, 4.) * .22;
    c += smoothstep(1.7 * s, 0., abs(d + 1.1 * s)) * (.16 + .62 * l * l);
    gl_FragColor = vec4(mix(c, plain, smoothstep(-.8, .8, d)), 1.);
  }`;

  let U, paper, picture;
  function setup() {
    const make = (kind, code) => { const o = gl.createShader(kind); gl.shaderSource(o, code); gl.compileShader(o); return o; };
    const program = gl.createProgram();
    gl.attachShader(program, make(gl.VERTEX_SHADER, "attribute vec2 a; void main() { gl_Position = vec4(a, 0., 1.); }"));
    gl.attachShader(program, make(gl.FRAGMENT_SHADER, FRAGMENT));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return false;
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.bindAttribLocation(program, 0, "a");
    gl.vertexAttribPointer(gl.getAttribLocation(program, "a"), 2, gl.FLOAT, false, 0, 0);
    U = Object.fromEntries(["R", "C", "B", "r", "s"].map(n => [n, gl.getUniformLocation(program, n)]));
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    return true;
  }

  // The wallpaper and the words, letter by letter where the page has put them.
  function lay() {
    const box = hero.getBoundingClientRect(), s = Math.min(devicePixelRatio || 1, 2, gl.getParameter(gl.MAX_TEXTURE_SIZE) / Math.max(box.width, box.height));
    canvas.width = Math.round(box.width * s);
    canvas.height = Math.round(box.height * s);
    paper = paper || document.createElement("canvas");
    paper.width = canvas.width;
    paper.height = canvas.height;
    const c = paper.getContext("2d"), z = Math.max(paper.width / picture.width, paper.height / picture.height);
    c.imageSmoothingQuality = "high";
    c.drawImage(picture, (paper.width - picture.width * z) / 2, (paper.height - picture.height * z) / 2, picture.width * z, picture.height * z);
    c.scale(s, s);
    c.fillStyle = "#f4f4ff";
    const range = document.createRange();
    for (const e of hero.querySelectorAll("h1, .words p")) {
      const look = getComputedStyle(e), text = e.firstChild;
      c.font = `${look.fontWeight} ${look.fontSize} ${look.fontFamily}`;
      const up = c.measureText("H").fontBoundingBoxAscent;
      for (let i = 0; i < text.length; i++) {
        range.setStart(text, i);
        range.setEnd(text, i + 1);
        const r = range.getClientRects()[0];
        if (r && r.width && text.data[i] !== " ") c.fillText(text.data[i], r.left - box.left, r.top - box.top + up);
      }
    }
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, paper);
    gl.viewport(0, 0, canvas.width, canvas.height);
    hero.dataset.scale = s;
  }

  function paint() {
    if (!ready || waiting) return;
    waiting = true;
    requestAnimationFrame(() => {
      waiting = false;
      const h = hero.getBoundingClientRect(), g = glass.getBoundingClientRect(), s = +hero.dataset.scale;
      gl.uniform2f(U.R, canvas.width, canvas.height);
      gl.uniform2f(U.C, (g.left - h.left + g.width / 2) * s, (g.top - h.top + g.height / 2) * s);
      gl.uniform2f(U.B, g.width / 2 * s, g.height / 2 * s);
      gl.uniform1f(U.r, Math.min(parseFloat(getComputedStyle(glass).borderTopLeftRadius), g.height / 2) * s);
      gl.uniform1f(U.s, s);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    });
  }

  // Once, at the start, it glides over the headline to its place.
  function arrive() {
    const g = glass.getBoundingClientRect(), h1 = hero.querySelector("h1").getBoundingClientRect();
    const from = [h1.left - g.left + h1.width * .1, h1.top - g.top + h1.height * .25], begin = performance.now();
    const step = now => {
      if (held) return;
      const t = Math.min(Math.max((now - begin) / 2300, 0), 1), left = 1 - (t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2);
      dx = from[0] * left;
      dy = from[1] * left;
      place();
      paint();
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  let held = null;
  glass.addEventListener("pointerdown", e => {
    held = [e.clientX - dx, e.clientY - dy, e.pointerType === "touch"];
    glass.setPointerCapture(e.pointerId);
  });
  // A finger moves it sideways only: up and down belongs to scrolling the page.
  glass.addEventListener("pointermove", e => { if (held && glass.hasPointerCapture(e.pointerId)) move(e.clientX - held[0], held[2] ? dy : e.clientY - held[1]); });
  glass.addEventListener("keydown", e => {
    const by = { ArrowLeft: [-24, 0], ArrowRight: [24, 0], ArrowUp: [0, -24], ArrowDown: [0, 24] }[e.key];
    if (by) { e.preventDefault(); held = held || [0, 0]; move(dx + by[0], dy + by[1]); }
  });

  if (gl) {
    picture = new Image();
    picture.src = "img/rocks.webp";
    const words = [...hero.querySelectorAll("h1, .words p")].map(e => { const l = getComputedStyle(e); return document.fonts.load(`${l.fontWeight} ${l.fontSize} ${l.fontFamily}`, e.textContent); });
    Promise.all([picture.decode(), ...words]).then(() => {
      if (!setup()) return;
      lay();
      ready = true;
      paint();
      requestAnimationFrame(() => { hero.classList.add("drawn"); if (!still) arrive(); });
      let width = innerWidth, height = hero.offsetHeight;
      new ResizeObserver(() => {
        if (innerWidth === width && hero.offsetHeight === height) return;
        width = innerWidth;
        height = hero.offsetHeight;
        lay();
        move(dx, dy);
      }).observe(hero);
      canvas.addEventListener("webglcontextlost", () => { ready = false; hero.classList.remove("drawn"); canvas.hidden = true; });
    }).catch(() => {});
  }
}
