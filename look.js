// The rules of a look, the same ones as in NSR 1: one word gives the same wallpaper here and there, colours
// become accents and folders in the same way, and the code of a look can be read by both.
"use strict";
const Look = (() => {
  const f = Math.fround, mod = (a, n) => ((a % n) + n) % n, clamp = (v, a, b) => Math.min(Math.max(v, a), b);

  // ---- Colours by lightness, strength and hue, so that every hue looks equally bright ----

  const raw = ([l, c, h]) => {
    const a = c * Math.cos(h * Math.PI / 180), b = c * Math.sin(h * Math.PI / 180);
    const L = (l + .39633778 * a + .21580376 * b) ** 3, M = (l - .105561346 * a - .06385417 * b) ** 3, S = (l - .08948418 * a - 1.2914855 * b) ** 3;
    return [4.0767417 * L - 3.3077116 * M + .23096994 * S, -1.268438 * L + 2.6097574 * M - .3413194 * S, -.0041960863 * L - .7034186 * M + 1.7076147 * S];
  };
  const fits = c => raw(c).every(v => v >= -.002 && v <= 1.002);

  /** 0 to 255 for each colour. What a screen cannot show gets weaker, never another hue. */
  const light = ([l, c, h]) => {
    if (!fits([l, c, h])) {
      let low = 0, high = c;
      for (let i = 0; i < 14; i++) { c = (low + high) / 2; if (fits([l, c, h])) low = c; else high = c; }
      c = low;
    }
    return raw([l, c, h]).map(v => { v = clamp(v, 0, 1); return 255 * (v <= .0031308 ? 12.92 * v : 1.055 * v ** (1 / 2.4) - .055); });
  };
  const rgb = lch => light(lch).map(v => Math.floor(v + .5));
  const linear = c => c.map(v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; });
  const lch = c => {
    const [r, g, b] = linear(c), q = Math.cbrt;
    const l = q(.41222146 * r + .53633255 * g + .051445995 * b), m = q(.2119035 * r + .6806995 * g + .10739696 * b), s = q(.08830246 * r + .28171885 * g + .6299787 * b);
    const A = 1.9779985 * l - 2.4285922 * m + .4505937 * s, B = .025904037 * l + .78277177 * m - .80867577 * s;
    return [.21045426 * l + .7936178 * m - .004072047 * s, Math.hypot(A, B), mod(Math.atan2(B, A) * 180 / Math.PI, 360)];
  };
  const bright = c => { const [r, g, b] = linear(c); return .2126 * r + .7152 * g + .0722 * b; };
  const contrast = (a, b) => { a = bright(a); b = bright(b); return (Math.max(a, b) + .05) / (Math.min(a, b) + .05); };
  const WHITE = [255, 255, 255];
  const wordsOn = c => contrast(c, WHITE) >= 2.2 ? WHITE : [22, 22, 26];
  const hex = c => "#" + c.map(v => v.toString(16).padStart(2, "0")).join("");

  /** The nearest colour that can be an accent: seen on black and on white glass. The hue stays. */
  const usable = c => {
    const [l, s, h] = lch(c), l2 = clamp(l, .52, .82), s2 = s < .02 ? s : Math.max(s, .1);
    return l === l2 && s === s2 ? c : rgb([l2, s2, h]);
  };
  /** A strong, bright paint with this hue. It carries white words. */
  const paint = h => {
    let l = .68;
    while (wordsOn(rgb([l, .2, h])) !== WHITE && l > .4) l -= .02;
    return rgb([l, .2, h]);
  };

  /** The colour a picture is remembered by. `pixels`: red, green, blue, alpha, and so on. */
  const accentOf = pixels => {
    const N = 24, wheel = Array.from({ length: N }, () => [0, 0, 0, 0]);
    for (let i = 0; i < pixels.length; i += 4) {
      const r = pixels[i] / 255, g = pixels[i + 1] / 255, b = pixels[i + 2] / 255, max = Math.max(r, g, b), range = max - Math.min(r, g, b);
      if (range < .08) continue;
      const hue = max === r ? mod((g - b) / range, 6) : max === g ? (b - r) / range + 2 : (r - g) / range + 4, w = range * range;
      const s = wheel[Math.min(Math.floor(hue / 6 * N), N - 1)];
      s[0] += w; s[1] += r * w; s[2] += g * w; s[3] += b * w;
    }
    const strength = i => wheel[i][0] + .5 * (wheel[(i + 1) % N][0] + wheel[(i + N - 1) % N][0]);
    let best = 0;
    for (let i = 1; i < N; i++) if (strength(i) >= strength(best)) best = i;
    const [weight, ...sum] = wheel[best];
    if (weight / Math.max(pixels.length / 4, 1) < .004) return [122, 122, 130];
    const color = sum.map(v => v / weight), max = Math.max(...color), min = Math.min(...color), low = Math.min(min / max, .36);
    let c = color.map(v => low + (v - min) / (max - min) * (1 - low));
    while (.2126 * c[0] ** 2.2 + .7152 * c[1] ** 2.2 + .0722 * c[2] ** 2.2 > .36) c = c.map(v => v * .97);
    return c.map(v => Math.round(v * 255));
  };

  // ---- Wallpapers from a formula: six bytes describe one ----

  function dice(seed) {
    const u64 = n => BigInt.asUintN(64, n);
    let s = u64(BigInt(seed));
    const next = () => {
      s = u64(s + 0x9e3779b97f4a7c15n);
      let z = s;
      z = u64((z ^ (z >> 30n)) * 0xbf58476d1ce4e5b9n);
      z = u64((z ^ (z >> 27n)) * 0x94d049bb133111ebn);
      return z ^ (z >> 31n);
    };
    return { next, between: (a, b) => f(f(a) + f(f(f(b) - f(a)) * f(Number(next() >> 40n) / 16777216))) };
  }
  const u32 = n => Number(BigInt.asUintN(32, n));

  const FAST = .1; // this part of the colour wheel, its end, belongs to the yellow greens, which nobody asks for
  const wheel = place => { const t = mod(place / 256, 1); return t < 1 - FAST ? 150 + 285 * t / (1 - FAST) : 435 + 75 * (t - 1 + FAST) / FAST; };

  /** The wallpaper that belongs to a word. */
  const named = word => {
    let hash = 0xcbf29ce484222325n;
    for (const b of new TextEncoder().encode(word.trim().toLowerCase())) hash = BigInt.asUintN(64, (hash ^ BigInt(b)) * 0x100000001b3n);
    const d = dice(hash), shape = u32(d.next()), way = d.between(36, 88), start = d.between(0, f(f(256 * f(1 - f(.1))) - way));
    const [from, by] = d.next() & 1n ? [f(start + way), -way] : [start, way];
    return { shape, from: Math.trunc(from), way: Math.trunc(by) };
  };
  /** From one place on the wheel (0 to 256) to another, the short way around. */
  const between = (from, to, shape) => {
    let way = mod(to - from + 128, 256) - 128;
    if (Math.abs(way) < 14) way = way < 0 ? -14 : 14;
    return { shape, from: mod(Math.round(from), 256), way: clamp(Math.sign(way) * Math.round(Math.abs(way)), -127, 127) };
  };
  const again = art => ({ ...art, shape: u32(dice(art.shape).next()) });
  const places = art => [art.from, mod(art.from + art.way, 256)];

  /** The colours along the sheets, 256 steps. */
  function colors(art, dark) {
    const stops = [0, .25, .5, .72, 1];
    const tones = dark ? [[.42, .17], [.52, .21], [.60, .20], [.70, .18], [.80, .13]] : [[.72, .11], [.78, .10], [.84, .09], [.89, .07], [.93, .05]];
    return Array.from({ length: 256 }, (_, i) => {
      const t = i / 255, k = [1, 2, 3].find(k => t < stops[k]) || 4, u = (t - stops[k - 1]) / (stops[k] - stops[k - 1]);
      const mix = n => tones[k - 1][n] + (tones[k][n] - tones[k - 1][n]) * u, h = wheel(art.from + art.way * t);
      const off = (mod(h - 108 + 180, 360) - 180) / 34;
      return light([mix(0) + (dark ? .2 * Math.exp(-off * off) * (1 - .55 * t) : 0), mix(1), h]);
    });
  }

  const FRAGMENT = `precision highp float;
  uniform sampler2D colors; uniform vec2 size, turn; uniform vec3 base, glow; uniform float count, night, sharp; uniform vec2 sheet[6]; uniform vec4 phase[6];
  vec3 at(float t) { return texture2D(colors, vec2((floor(clamp(t, 0., 1.) * 255. + .5) + .5) / 256., .5)).rgb * 255.; }
  float dust(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main() {
    vec2 p = floor(vec2(gl_FragCoord.x, size.y - gl_FragCoord.y)), a = p / size - .5;
    float x = a.x * size.x / size.y, u = x * turn.y + a.y * turn.x, v = -x * turn.x + a.y * turn.y;
    vec3 c = base + night * glow * .55 * exp(-(pow((u - .1) / .9, 2.) + pow((v + .35) / .45, 2.)));
    for (int i = 0; i < 6; i++) {
      if (float(i) >= count) break;
      float d = v - (sheet[i].x + .17 * sin(1.55 * u + phase[i].x) + .0765 * sin(3.1 * u + phase[i].y));
      if (d < -.4) continue;
      float cover = clamp(d * sharp + .5, 0., 1.), shade = 1. - mix(.16, .62, night) * exp(min(d, 0.) / .055) * (1. - cover);
      if (cover <= 0.) { c *= shade; continue; }
      float t = clamp(d / sheet[i].y, 0., 1.), roll = exp(-t * 3.2), wave = .5 + .5 * sin(2.3 * u + phase[i].w + 2.6 * t), f = float(i) / (count - 1.);
      vec3 k = at(f * .8 + .22 * t + .1 * (wave - .5));
      if (night > .5) k *= .2 + .8 * roll * (.55 + .45 * wave) + .16 * wave * (1. - t);
      else k = (k + (255. - k) * .4125 * roll * (.6 + .4 * wave)) * (1. - .1 * t * (1. - wave));
      float crest = exp(-max(d, 0.) / .0035) * cover * (.35 + .65 * wave) * mix(.75, .42, night);
      c = c * shade * (1. - cover) + (k + (255. - k) * crest) * cover;
    }
    c *= 1. - night * .24 * pow(clamp(length(vec2(a.x * 1.1, a.y)) - .25, 0., 1.), 1.5);
    vec3 e = (c - 215.) / 40., soft = 215. + 40. * (1. - 2. / (exp(2. * e) + 1.));
    c = mix(c, soft, step(215., c)) + dust(p) + dust(p + 71.) - 1.;
    gl_FragColor = vec4(c / 255., 1.);
  }`;

  let gl, U;
  function setup() {
    gl = document.createElement("canvas").getContext("webgl", { alpha: false, antialias: false, preserveDrawingBuffer: true });
    if (!gl) return gl = null;
    const program = gl.createProgram();
    for (const [kind, code] of [[gl.VERTEX_SHADER, "attribute vec2 a; void main() { gl_Position = vec4(a, 0., 1.); }"], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
      const s = gl.createShader(kind);
      gl.shaderSource(s, code);
      gl.compileShader(s);
      gl.attachShader(program, s);
    }
    gl.bindAttribLocation(program, 0, "a");
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return gl = null;
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    U = Object.fromEntries(["size", "turn", "base", "glow", "count", "night", "sharp", "sheet", "phase"].map(n => [n, gl.getUniformLocation(program, n)]));
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    return gl;
  }

  /** Draw it. Gives a canvas that is used again by the next call, or nothing if this browser has no WebGL. */
  function draw(art, w, h, dark) {
    if (gl === undefined) setup();
    if (!gl || gl.isContextLost()) return null;
    const d = dice(art.shape), count = 4 + Number(d.next() % 3n), angle = d.between(-38, 34) * Math.PI / 180, spread = d.between(.85, 1.2);
    const sheets = [], phases = [];
    for (let i = 0; i < count; i++) {
      const p = [0, 0, 0, 0].map(() => d.between(0, 2 * Math.PI));
      sheets.push(-.42 + .86 * i / (count - 1) * spread, .5 + .16 * Math.sin(p[2]));
      phases.push(...p);
    }
    const all = colors(art, dark), first = dark ? all[0].map(v => v * .05) : light([.95, .03, wheel(art.from)]);
    gl.canvas.width = w;
    gl.canvas.height = h;
    gl.viewport(0, 0, w, h);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 256, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(all.flatMap(c => [...c.map(v => Math.round(v)), 255])));
    gl.uniform2f(U.size, w, h);
    gl.uniform2f(U.turn, Math.sin(angle), Math.cos(angle));
    gl.uniform3fv(U.base, first);
    gl.uniform3fv(U.glow, all[Math.floor(.15 * 255 + .5)]);
    gl.uniform1f(U.count, count);
    gl.uniform1f(U.night, dark ? 1 : 0);
    gl.uniform1f(U.sharp, h / Math.max(1.6 * h / 1080, 1));
    gl.uniform2fv(U.sheet, new Float32Array(12).map((_, i) => sheets[i] || 0));
    gl.uniform4fv(U.phase, new Float32Array(24).map((_, i) => phases[i] || 0));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    return gl.canvas;
  }

  // ---- Folders with a colour and a symbol ----

  const COLORS = [["Red", 25], ["Orange", 55], ["Yellow", 90], ["Green", 148], ["Teal", 190], ["Blue", 251], ["Indigo", 278], ["Purple", 308], ["Pink", 355], ["Graphite", null]];
  const SYMBOLS = [
    ["Star", '<path d="M12 3.6l2.6 5.300 5.800.8-4.200 4.100 1 5.800L12 16.900l-5.200 2.700 1-5.800L3.600 9.700l5.800-.8z" fill="C"/>'],
    ["Heart", '<path d="M12 20C6 15.600 3.500 12.500 3.500 9.200A4.400 4.400 0 0 1 12 7.600a4.400 4.400 0 0 1 8.500 1.600C20.500 12.500 18 15.600 12 20z" fill="C"/>'],
    ["Home", '<path d="M3.800 11.500 12 4.500l8.200 7M6 10v9.500h12V10M10 19.500v-5h4v5"/>'],
    ["Work", '<rect x="3.500" y="7.500" width="17" height="12" rx="2.400"/><path d="M9 7.500V6a1.500 1.500 0 0 1 1.500-1.500h3A1.500 1.500 0 0 1 15 6v1.500M3.500 13h17M12 12v2.200"/>'],
    ["School", '<path d="M12 5 2.500 9.500 12 14l9.500-4.500zM6.500 11.800V16c1.500 1.600 3.300 2.400 5.500 2.400s4-.8 5.500-2.400v-4.200M21.500 9.500V15"/>'],
    ["Book", '<path d="M12 7c-1.800-1.500-4.300-2-8-2v13c3.700 0 6.200.5 8 2 1.800-1.500 4.300-2 8-2V5c-3.700 0-6.200.5-8 2zM12 7v13"/>'],
    ["Code", '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M13.700 5l-3.400 14"/>'],
    ["Games", '<path d="M7.500 7.500h9a5 5 0 0 1 4.900 4l.6 3.500a2.700 2.700 0 0 1-4.800 2.100L15.500 15h-7l-1.700 2.100A2.700 2.700 0 0 1 2 15l.6-3.500a5 5 0 0 1 4.900-4zM8 10v3M6.500 11.500h3"/><circle cx="16.200" cy="11.500" r="1.200" fill="C" stroke="none"/>'],
    ["Camera", '<path d="M4.500 8h3l1.600-2.500h5.800L16.500 8h3A1.500 1.500 0 0 1 21 9.500v8a1.500 1.500 0 0 1-1.500 1.500h-15A1.500 1.500 0 0 1 3 17.500v-8A1.500 1.500 0 0 1 4.500 8z"/><circle cx="12" cy="13.200" r="3.200"/>'],
    ["Film", '<rect x="3.500" y="5" width="17" height="14" rx="2.400"/><path d="M8 5v14M16 5v14M3.500 12h17"/>'],
    ["Music", '<path d="M9 17.500V6l10-2v11.500"/><circle cx="6.800" cy="17.500" r="2.400" fill="C"/><circle cx="16.800" cy="15.500" r="2.400" fill="C"/>'],
    ["Art", '<path d="M12 3.500a8.500 8.500 0 1 0 0 17c1.500 0 2-1 1.600-2.200-.6-1.800.4-3.300 2.400-3.300h1.800c1.800 0 2.700-1.300 2.700-3 0-4.700-3.800-8.500-8.500-8.500z"/><circle cx="8" cy="10" r="1.200" fill="C" stroke="none"/><circle cx="12" cy="7.600" r="1.200" fill="C" stroke="none"/><circle cx="16" cy="9.800" r="1.200" fill="C" stroke="none"/>'],
    ["Money", '<rect x="2.800" y="6" width="18.400" height="12" rx="2.200"/><circle cx="12" cy="12" r="2.700"/><path d="M6 12h.1M18 12h.1" stroke-width="2.600"/>'],
    ["Travel", '<path d="M12 3c1 0 1.600 1 1.600 2.500V9.500l7 4.200v2l-7-2.200v4l2.200 1.700v1.500L12 19.600l-3.800 1.100v-1.500l2.200-1.700v-4l-7 2.200v-2l7-4.200V5.500C10.400 4 11 3 12 3z" fill="C" stroke-width="1"/>'],
    ["Car", '<path d="M4 16.500v-4l2-5.500a1.800 1.800 0 0 1 1.700-1.200h8.600A1.800 1.800 0 0 1 18 7l2 5.500v4zM4 12.500h16M5.500 16.500v2M18.500 16.500v2"/>'],
    ["Food", '<path d="M7 3.500v17M4 3.500V8a3 3 0 0 0 6 0V3.500M17 20.500v-7h-2.500V8c0-2.500 1-4.500 2.500-4.500z"/>'],
    ["Sport", '<circle cx="12" cy="12" r="8.500"/><path d="M3.500 12h17M12 3.500v17M6 6c3.300 3.500 3.300 8.500 0 12M18 6c-3.300 3.500-3.300 8.500 0 12"/>'],
    ["Health", '<path d="M9.500 4h5v5.500H20v5h-5.500V20h-5v-5.500H4v-5h5.500z" fill="C"/>'],
    ["Nature", '<path d="M5 19C5 9 10.500 4.500 20 4.500 20 14 15.500 18.500 8 17.500M5 19c1.500-4 4-6.500 8-8.500"/>'],
    ["Gift", '<path d="M4 8.500h16v4H4zM5.500 12.500v7.500h13v-7.500M12 8.500V20M12 8.500C8 8.500 6.500 7 7.200 5.300 8 3.500 11 4 12 8.500zM12 8.500c4 0 5.500-1.500 4.800-3.200C16 3.500 13 4 12 8.500z"/>'],
    ["Messages", '<path d="M5.500 5h13A2.500 2.500 0 0 1 21 7.500v6a2.500 2.500 0 0 1-2.500 2.500H11l-4.500 4v-4h-1A2.500 2.500 0 0 1 3 13.500v-6A2.500 2.500 0 0 1 5.500 5z"/>'],
    ["Key", '<circle cx="8" cy="15.500" r="4.200"/><path d="M11 12.500 19.500 4M16 7.500l2.800 2.800M13.500 10l2 2"/>'],
    ["Important", '<path d="M13.200 3 5.500 13.500h6L10.800 21l7.700-10.500h-6z" fill="C"/>'],
    ["Tools", '<path d="M14.500 6.500a4.500 4.500 0 0 1 5.700-.9l-3 3 1.200 1.200 3-3a4.500 4.500 0 0 1-6 5.600L8 20a2.100 2.100 0 0 1-3-3l7.500-7.500a4.500 4.500 0 0 1 2-3z"/>']];
  const KINDS = { documents: "M50 66h28M50 76h28M50 86h18", download: "M64 62v26m-11-11l11 11l11-11", music: "M57 87V65l19-4v22M57 87a4 4 0 1 1-.1-.5M76 83a4 4 0 1 1-.1-.5", pictures: "M47 88l12-14l8 8l6-6l9 12z", videos: "M57 64l20 12l-20 12z", public: "M52 86c2-9 22-9 24 0M64 72a5 5 0 1 0 0-10a5 5 0 1 0 0 10", templates: "M50 64h28v24h-28zM50 72h28", desktop: "M48 62h32v20h-32zM58 89h12" }; // the drawings of the folders everybody has
  const tones = (hue, strength) => [[.683, .158], [.598, .163], [.798, .113], [.679, .160]].map(([l, c]) => {
    const off = hue === null ? 9 : (mod(hue - 95 + 180, 360) - 180) / 40;
    return rgb([l + .1 * Math.exp(-off * off), hue === null ? .008 : c * strength, hue === null ? 270 : hue]);
  });
  const plainTones = c => {
    if (!c) return [[0x3f, 0x9d, 0xf5], [0x2b, 0x7f, 0xe0], [0x7c, 0xc6, 0xff], [0x3f, 0x9b, 0xf7]];
    const [, s, h] = lch(c);
    return s < .035 ? tones(null, 1) : tones(h, clamp(s / .16, .45, 1.12));
  };
  const swatch = i => tones(COLORS[i][1], 1)[3];
  let ids = 0;
  /** A folder as SVG. `color`, `symbol`: its own, as places in the lists; `all`: the colour of folders without one, none is blue. */
  const folder = (kind, color, symbol, all) => {
    const [a, b, c, d] = (color === null ? plainTones(all) : tones(COLORS[color][1], 1)).map(hex), id = "y" + ids++;
    const front = color === null ? plainTones(all)[3] : swatch(color), ink = contrast(front, WHITE) < 2.1 ? hex(rgb([.42, .09, lch(front)[2]])) : "#ffffff";
    const drawing = symbol !== null
      ? `<g transform="translate(41 51) scale(1.92)" fill="none" stroke="${ink}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" opacity=".88">${SYMBOLS[symbol][1].replaceAll('"C"', `"${ink}"`)}</g>`
      : KINDS[kind] ? `<path d="${KINDS[kind]}" fill="none" stroke="${ink}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" stroke-opacity=".82"/>` : "";
    return `<svg viewBox="0 0 128 128" aria-hidden="true"><defs><linearGradient id="${id}b" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient><linearGradient id="${id}f" x1="0" y1="0" x2="0" y2="1"><stop stop-color="${c}"/><stop offset="1" stop-color="${d}"/></linearGradient></defs><path d="M14 35a11 11 0 0 1 11-11h29c4 0 5 1.5 7 4s4 4 8 4h34a11 11 0 0 1 11 11V95H14Z" fill="url(#${id}b)"/><path d="M14 53.5a11 11 0 0 1 11-11h78a11 11 0 0 1 11 11V95a11 11 0 0 1-11 11h-78a11 11 0 0 1-11-11Z" fill="url(#${id}f)"/><path d="M25 43.200h78" stroke="#fff" stroke-opacity=".45" stroke-width="1.500"/>${drawing}</svg>`;
  };

  // ---- The code of a look ----

  const LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
  const WALLS = ["Rocks Dark", "Rocks Light", "Tide", "Ember", "Slate"];
  const plain = { name: "My look", dark: true, wall: { kind: "pair" }, accent: [10, 132, 255], glass: 0, folders: "blue", size: 52, magnify: true, side: 0, hideDock: 1, hideBar: 1, face: 0, widgets: null };
  const own = (name, shape, from, way, dark) => ({ ...plain, name, dark, wall: { kind: "own", art: { shape, from, way } }, accent: "match", folders: "accent" });
  const BUILT_IN = [{ ...plain, name: "Rocks" }, { ...plain, name: "Morning", dark: false }, own("Lagoon", 0x51c07a11, 18, 52, true), own("Berry", 0x0b3e2290, 196, -62, true), own("Blossom", 0x771044e2, 150, 44, false),
    { ...plain, name: "Quiet", wall: { kind: "ours", at: 4 }, accent: [122, 122, 130], glass: 1, folders: "accent", magnify: false, face: 1 }];

  /** A name that is safe to show: no control characters or direction marks, not too long, never empty. */
  const tidy = name => {
    let out = "", long = 0;
    for (const c of name.trim()) {
      const n = c.codePointAt(0), size = new TextEncoder().encode(c).length;
      if (long + size > 24) break;
      if (n < 32 || n >= 127 && n < 160 || n >= 0x200b && n <= 0x200f || n >= 0x202a && n <= 0x202e || n >= 0x2060 && n <= 0x2069 || n === 0xfeff) continue;
      out += c;
      long += size;
    }
    return out.trim() || "My look";
  };
  const sum = b => {
    let c = 0xffff;
    for (const v of b) { c ^= v << 8; for (let i = 0; i < 8; i++) c = (c & 0x8000 ? c << 1 ^ 0x1021 : c << 1) & 0xffff; }
    return [c >> 8, c & 255];
  };
  const bytes = l => {
    const art = l.wall.art, name = new TextEncoder().encode(tidy(l.name));
    const b = [1, +l.dark | l.glass << 1 | l.magnify << 3 | l.side << 4 | (l.widgets ? 64 : 0) | (l.accent === "match" ? 128 : 0), l.size,
      l.hideDock | l.hideBar << 2 | { pair: 0, ours: 1, own: 2, keep: 3 }[l.wall.kind] << 4 | (l.folders === "blue" ? 0 : l.folders === "accent" ? 1 : 2) << 6, l.face];
    if (l.accent !== "match") b.push(...l.accent);
    if (Array.isArray(l.folders)) b.push(...l.folders);
    if (l.wall.kind === "ours") b.push(l.wall.at);
    if (l.wall.kind === "own") b.push(art.shape >>> 24, art.shape >>> 16 & 255, art.shape >>> 8 & 255, art.shape & 255, art.from, art.way & 255);
    b.push(name.length, ...name);
    if (l.widgets) { b.push(l.widgets.length); for (const [kind, size, column, row] of l.widgets) b.push(kind << 2 | size, column << 4 | row); }
    return [...b, ...sum(b)];
  };
  const write = l => {
    const b = bytes(l);
    let out = "";
    for (let i = 0; i < b.length; i += 3) {
      const three = b.slice(i, i + 3), n = three.reduce((n, v) => n << 8 | v, 0) << 8 * (3 - three.length);
      for (let k = 0; k <= three.length; k++) out += LETTERS[n >> 18 - 6 * k & 63];
    }
    return out;
  };
  /** Null for everything that is not exactly a look. */
  const read = code => {
    if (code.length > 200) return null;
    const all = [];
    let hold = 0, bits = 0;
    for (const c of code) {
      const v = LETTERS.indexOf(c);
      if (v < 0) return null;
      hold = hold << 6 | v;
      bits += 6;
      if (bits >= 8) { bits -= 8; all.push(hold >> bits & 255); hold &= (1 << bits) - 1; }
    }
    const b = all.slice(0, -2);
    if (all.length < 8 || String(sum(b)) !== String(all.slice(-2))) return null;
    let at = 0, good = true;
    const next = () => { if (at >= b.length) good = false; return b[at++] || 0; }, three = () => [next(), next(), next()];
    if (next() !== 1) return null;
    const flags = next(), size = next(), more = next(), face = next(), glass = flags >> 1 & 3, side = flags >> 4 & 3, hideDock = more & 3, hideBar = more >> 2 & 3;
    const accent = flags & 128 ? "match" : usable(three()), kind = more >> 6, folders = kind === 0 ? "blue" : kind === 1 ? "accent" : three();
    const wall = [() => ({ kind: "pair" }), () => ({ kind: "ours", at: next() }), () => { const [a, b, c] = three(), d = next(), from = next(), way = next() << 24 >> 24; return { kind: "own", art: { shape: (a << 24 | b << 16 | c << 8 | d) >>> 0, from, way } }; }, () => ({ kind: "keep" })][more >> 4 & 3]();
    const letters = Uint8Array.from({ length: next() }, next);
    let widgets = null, name;
    if (flags & 64) { const n = next(); widgets = n <= 16 ? Array.from({ length: n }, () => { const a = next(), b = next(); return [a >> 2, a & 3, b >> 4, b & 15]; }) : (good = false, null); }
    try { name = new TextDecoder("utf-8", { fatal: true }).decode(letters); } catch { return null; }
    if (!good || at !== b.length || kind > 2 || glass > 2 || side > 2 || hideDock > 2 || hideBar > 2 || wall.at >= WALLS.length) return null;
    return { name: tidy(name), dark: !!(flags & 1), wall, accent, glass, folders, size: clamp(size, 32, 72), magnify: !!(flags & 8), side, hideDock, hideBar, face: face < 4 ? face : 0, widgets };
  };

  return { rgb, lch, hex, usable, paint, wordsOn, accentOf, named, between, again, places, wheel, draw, COLORS, SYMBOLS, plainTones, swatch, folder, WALLS, BUILT_IN, plain, tidy, write, read };
})();
