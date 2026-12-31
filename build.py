"""Writes index.html. The folds repeat, so they are drawn here; everything else is plain text.
    py -3 website/build.py"""
import hashlib
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
HOME = "https://nisulrocks.github.io/nsr/"
GOOGLE = "hmaT1w9IRdoD-4yM02n4oxquNrJyA7nho0cVwvcL0II"   # shows Google that the page is ours; has to stay
# The upper edge of a fold, 1440 wide and 260 high, stretched to the width of the window.
CURVES = ["M0 226C230 204 410 60 720 74S1180 176 1440 28", "M0 58C260 20 430 196 760 188S1200 26 1440 92",
          "M0 204C210 226 420 92 700 66S1240 98 1440 190", "M0 40C330 24 470 214 800 206S1230 90 1440 44",
          "M0 210C300 230 520 44 830 52S1290 190 1440 150", "M0 70C240 128 470 236 790 176S1230 18 1440 60",
          "M0 190C190 232 400 128 690 84S1200 40 1440 164", "M0 52C290 8 450 170 770 198S1240 120 1440 36", "M0 216C260 210 440 30 760 62S1210 200 1440 96"]


def fresh(name):
    # Browsers keep these files for ten minutes. A new mark with every change, so that nobody sees the new page with the old look.
    return f"{name}?{hashlib.sha256((HERE / name).read_bytes().replace(b'\r', b'')).hexdigest()[:8]}"


def fold(i, colour, name, inside, label=None):
    c = CURVES[i]
    # Past both sides, so that no soft edge ends inside the window.
    start, rest = c[1:].split("C", 1)
    long = f"M-160 {start.split()[1]}H0C{rest}H1600"
    return f"""
<section class="fold {colour}" id="{name}" aria-labelledby="{name}-h">
<svg class="edge" viewBox="0 0 1440 260" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="g{i}" gradientUnits="userSpaceOnUse" x1="0" y1="20" x2="0" y2="260"><stop offset="0" stop-color="var(--crest)"/><stop offset="1" stop-color="var(--mid)"/></linearGradient><linearGradient id="f{i}" gradientUnits="userSpaceOnUse" x1="0" y1="190" x2="0" y2="256"><stop stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="m{i}" maskUnits="userSpaceOnUse" x="-160" y="-60" width="1760" height="330"><path d="M-160-60H1600V270H-160Z" fill="url(#f{i})"/></mask><clipPath id="c{i}"><path d="{c}V260H0Z"/></clipPath></defs><path class="shade" d="{long}V300H-160Z"/><path class="body" d="{c}V260H0Z" style="fill:url(#g{i})"/><g clip-path="url(#c{i})"><g mask="url(#m{i})"><path class="glow" d="{long}"/></g><path class="rim" d="{long}"/></g></svg>
<div class="inside">
{inside.strip()}
</div>
</section>"""


N = '<svg viewBox="70 60 372 392" aria-hidden="true"><path d="M116 410V162A60 60 0 0 1 234.83 150.23L277.17 361.77A60 60 0 0 0 396 350V102" fill="none" stroke="currentColor" stroke-width="70" stroke-linecap="round" stroke-linejoin="round"/></svg>'
APPS = [("Files", "Files"), ("TextEditor", "Text Editor"), ("Terminal", "Terminal"), ("Monitor", "System Monitor"), ("Devices", "Device Manager"), ("Disks", "Disk Utility"),
        ("Player", "Player"), ("Preview", "Preview"), ("Weather", "Weather"), ("Calculator", "Calculator"), ("Screenshot", "Screenshot"), ("Keyboard", "Keyboard"), ("Store", "App Store"), ("Settings", "Settings")]
RACE = [("NSR 1", "1.9", "ours"), ("Linux Mint 27, Cinnamon", "5.0", ""), ("Linux Mint 27, Xfce", "8.1", "")]
ASKED = [
    ("When can I download it?", "We expect mid 2027. The download will be right here on this page: one ISO file that you write to a USB stick and start your computer from, as with any other Linux."),
    ("What does NSR stand for?", "NSR 1 is short for NS-Rocks 1. NS is our studio, Nisulrocks Studios, and Rocks is the name of this version. If you see NSR1 or NSR OS somewhere, that is the same operating system."),
    ("How much memory does it need?", "2 GB is the least we would use. We tried it with 1 GB: it starts and our own apps run, but websites get slow."),
    ("Is it just a reskin of Fedora?", "No. NSR 1 is based on Fedora Linux: the kernel, the drivers and the system packages come from there. The window system, the desktop, the login screen and the apps on this page are our own programs, built with open source toolkits."),
    ("Is NSR 1 open source?", "Partly. The open source programs in it stay open source, and their code is on GitHub together with everything we changed in them. Our own desktop and apps are not open source."),
    ("Can I install normal Linux apps?", "Yes. The App Store has the apps from Flathub. Firefox and LibreOffice are there from the start, and Google Chrome is one click in the Welcome."),
    ("Do my Windows programs run?", "Many do not have to: type the name of an app into the App Store, and you get its version for NSR or its website as an app. If there is none, double-click the Windows program and NSR tries to run it, sealed off from your files. It uses Wine for that: many programs run, others do not. Microsoft Office, Adobe programs and games with strict cheat protection do not."),
    ("What about games?", "Steam is in the App Store, and the Games library shows what you have and whether it runs. We have only tried a handful of real games so far, so we promise no frame rates. Games whose anti-cheat shuts out Linux cannot be played online."),
    ("Does it run on a Raspberry Pi?", "No. It needs a 64-bit Intel or AMD processor, the kind in most laptops and PCs."),
]

# One real picture of the desktop, taken apart: name, place and corner in a picture of 3840x2160, height above the wallpaper.
PARTS = [("back", 0, 0, 3840, 2160, 2, 0), ("clock", 3188, 96, 616, 204, 36, .42), ("calendar", 3188, 328, 616, 436, 36, .42), ("rings", 3188, 792, 616, 204, 36, .42),
         ("todo", 3188, 1024, 616, 204, 36, .42), ("term", 240, 720, 1720, 1080, 28, .95), ("files", 860, 260, 2080, 1320, 28, 1.48), ("dock", 1450, 2006, 940, 140, 44, 2),
         ("bar", 0, 0, 3840, 60, 2, 2), ("cc", 3096, 74, 728, 730, 44, 2.5)]


def part(name, x, y, w, h, r, z):
    place = f"left:{x / 38.4:.2f}%;top:{y / 21.6:.2f}%;width:{w / 38.4:.2f}%;border-radius:{r / 38.4:.2f}cqw;--z:{z}"
    return f'<img src="img/parts/{name}.webp" width="{round(w / 2.4)}" height="{round(h / 2.4)}" alt="" loading="lazy" style="{place}">'


# From the surface down. What a reskin touches is only the first one.
LAYERS = [("Colours and icons", "Wallpapers, folders, file pictures, small symbols"), ("Apps", "Files, Settings, App Store, Games and more"), ("Desktop", "Menu bar, dock, widgets, search, login and lock screen"),
          ("Behind the scenes", "Settings, game mode, sharing your screen, checking updates"), ("Window system", "Every window, the glass, displays, mouse and keyboard"),
          ("Open source toolkits", "Smithay for the window system, libcosmic for the apps, and many more"), ("Fedora Linux", "System packages, drivers and the Linux kernel")]
WAVES = ["M0 44C240 60 470 6 760 16S1220 52 1440 22", "M0 14C260 0 500 54 800 44S1250 8 1440 34", "M0 40C200 58 480 20 720 10S1180 46 1440 48", "M0 20C300 6 460 50 780 50S1200 4 1440 18",
         "M0 46C230 52 520 4 820 14S1260 58 1440 30", "M0 12C280 14 440 56 760 46S1230 10 1440 42", "M0 42C250 60 490 12 790 8S1190 40 1440 20"]


def layer(i, name, what):
    ours = i < 5
    return f"""<li class="{'ours' if ours else 'theirs'}{' skin' if i == 0 else ''}" style="--i:{i}"><svg viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path class="rock" d="{WAVES[i]}V62H0Z"/><path class="line" d="{WAVES[i]}"/></svg>
<div><strong>{name}</strong><span>{what}</span><em class="if-skin">{'Changed' if i == 0 else 'Left as it was'}</em><em class="if-nsr">{'Ours' if ours else 'Open source'}</em></div></li>"""


BEFORE = [("Moving a glass window: how much of one processor core it needs", "70 %", "17 %"), ("Opening a window, until it is complete", "59 ms", "18 ms"),
          ("From the mouse to the screen", "27 ms", "20 ms"), ("Memory the window system itself needs", "85 MB", "71 MB")]

look = fold(0, "cobalt", "look", f"""
<h2 id="look-h">Glass that bends the light</h2>
<p class="lead">Bars, dock and widgets are made of glass that bends what is behind it. This is a picture of the running system, not a drawing.</p>
<input class="pick" type="radio" name="mode" id="dark" checked><input class="pick" type="radio" name="mode" id="light">
<div class="switch"><label for="dark">Dark</label><label for="light">Light</label></div>
<div class="shot"><img src="img/desktop-dark.webp" width="1920" height="1080" alt="The NSR 1 desktop in dark colours: Files with documents and the Calculator as glass windows, widgets on the right, the dock below" loading="lazy"><img class="day" src="img/desktop-light.webp" width="1920" height="1080" alt="The same desktop in light colours" fetchpriority="low" decoding="sync"></div>
<h3>The same desktop, taken apart</h3>
<p class="lead">Menu bar, dock, widgets and windows are separate sheets. Our window system puts them together, up to 75 times a second in our test.</p>
<label class="slide" hidden>Together<input type="range" id="apart" min="0" max="100" value="80" aria-label="Take the desktop apart">Apart</label>
<div class="apart" role="img" aria-label="The sheets of the NSR 1 desktop floating above each other: wallpaper, widgets, two windows, dock, menu bar and quick settings"><div class="sheets">
{chr(10).join(part(*p) for p in PARTS)}
</div></div>
""")
built = fold(1, "night", "layers", f"""
<h2 id="layers-h">Not just a reskin</h2>
<p class="lead">A reskin takes a finished desktop and gives it new colours and icons. NSR 1 goes deeper: the apps, the desktop and the window system are our own programs. See how far down each one reaches.</p>
<input class="pick" type="radio" name="depth" id="skin"><input class="pick" type="radio" name="depth" id="nsr" checked>
<div class="switch"><label for="skin">A reskin</label><label for="nsr">NSR 1</label></div>
<ol class="strata">
{chr(10).join(layer(i, *l) for i, l in enumerate(LAYERS))}
</ol>
<div class="bedrock">
<p>NSR 1 has more than 76,000 lines of Rust of its own, not counting empty lines and comments. The window system alone is 18,000 of them.</p>
<p>What carries it is the work of others: Linux, Fedora and the toolkits. Firefox, LibreOffice, Steam and Wine are not ours either.</p>
</div>
""")
windows = fold(2, "violet", "windows", f"""
<h2 id="windows-h">Our own window system</h2>
<p class="lead">It draws every window, bends the light behind the glass and listens to mouse and keyboard. We wrote it from scratch, on the open source toolkit Smithay. NSR 1 has run on it since December 2026.</p>
<div class="pair" id="pair">
<figure><video src="img/window-before.mp4" poster="img/window-before.webp" width="1152" height="648" muted playsinline preload="none"></video><figcaption><strong>Before</strong> 41 to 50 pictures a second</figcaption></figure>
<figure><video src="img/window-now.mp4" poster="img/window-now.webp" width="1152" height="648" muted playsinline preload="none"></video><figcaption><strong>Now</strong> 73 pictures a second</figcaption></figure>
</div>
<button id="play" type="button" hidden>Play both</button>
<table class="numbers">
<thead><tr><th scope="col">The same work on both</th><th scope="col">Before</th><th scope="col">Now</th></tr></thead>
<tbody>
{chr(10).join(f'<tr><th scope="row">{w}</th><td>{b}</td><td>{n}</td></tr>' for w, b, n in BEFORE)}
</tbody>
</table>
<p class="small">Our own measurement on 30 December 2026: virtual machines with 2 processor cores, 2 GB of memory and 75 pictures a second, using the graphics card of the computer around them. Your laptop will give other numbers. “Before” is the window system of COSMIC with our glass, good software that NSR 1 used until then. Both films are real recordings in real time, shown with 60 pictures a second.</p>
<dl class="also">
<div><dt>Several displays</dt><dd>Unplug a monitor, and its windows move to where you can see them. Plug it in again, and they go back to their places.</dd></div>
<div><dt>Sharing your screen</dt><dd>You choose what an app sees: a display, one window or a part of the screen. A sign in the menu bar shows who is watching, and stops it.</dd></div>
<div><dt>Programs that misbehave</dt><dd>We ran 15,556 broken programs against it in eight minutes. It did not crash.</dd></div>
</dl>
""")
speed = fold(3, "orchid", "speed", f"""
<h2 id="speed-h">Password in, desktop there</h2>
<p class="lead">The time from pressing Enter on the login screen to a desktop you can use.</p>
<dl class="race" id="race">
{chr(10).join(f'<div class="{c}" style="--t:{t}"><dt>{n}</dt><dd data-t="{t}">{t} s</dd><i></i></div>' for n, t, c in RACE)}
</dl>
<button id="run" type="button" hidden>Run it in real time</button>
<p class="small">Our own measurement on 26 December 2026: cold start, the same virtual machine for all three, 2 processor cores, 2 GB of memory, no graphics card. Reaching the login screen takes about as long on all of them. With six apps open, NSR 1 used 730 MB of memory, Mint Cinnamon 1,282 MB and Mint Xfce 1,028 MB.</p>
""")
games = fold(4, "magenta", "games", """
<h2 id="games-h">All your games in one library</h2>
<p class="lead">Games from Steam, Heroic and the App Store stand side by side, with a word on each: does it run here? Type the name of a game you do not have yet, and the library tells you that too.</p>
<div class="shot"><img src="img/games.webp" width="1920" height="1080" alt="The Games library on the NSR 1 desktop with eight games, each marked as Runs: DOGWALK, Vecter, Retrocycles, 0 A.D., OpenTTD, SuperTux 2, SuperTuxKart and Xonotic" loading="lazy"></div>
<h3>Game mode comes on by itself</h3>
<p class="lead">When a game fills the screen, the rest of the computer steps back. Pictures a second while an update and two other programs keep the processor busy:</p>
<dl class="race fps">
<div style="--t:44"><dt>Without game mode</dt><dd>43 to 45</dd><i></i></div>
<div class="ours" style="--t:60"><dt>With game mode</dt><dd>60</dd><i></i></div>
</dl>
<ul class="does">
<li>The game gets most of the processor and the disk.</li>
<li>Its memory is not taken away for other programs.</li>
<li>Updates, backups and checks wait until you have finished.</li>
<li>The screen stays on, and with the charger the computer runs at full speed.</li>
<li>Windows games in Wine and Proton use ntsync, a faster way for the parts of a game to wait for each other.</li>
</ul>
<p class="small">Our own measurement on 30 December 2026 in a virtual machine with 2 processor cores and 2 GB of memory, with a test program that asks for 60 pictures a second and no more. It is not a real game. How smoothly a game runs depends on your graphics. The word on each game comes from Valve’s tests and from areweanticheatyet.com. In the picture: DOGWALK, (CC) Blender Foundation, <a href="https://studio.blender.org/dogwalk" rel="noopener">studio.blender.org/dogwalk</a>, CC BY 4.0, <a href="https://store.steampowered.com/app/1175140" rel="noopener">Vecter</a> by Taranasus and six free games.</p>
""")
apps = fold(5, "rose", "apps", f"""
<h2 id="apps-h">Fourteen apps of our own</h2>
<p class="lead">Written in Rust and made for this desktop. We timed six of them: opened a second time, the window was finished after 0.17 seconds on average.</p>
<ul class="apps">
{chr(10).join(f'<li><img src="img/apps/{f}.svg" width="98" height="98" alt="" loading="lazy">{n}</li>' for f, n in APPS)}
</ul>
<p class="lead">Firefox is there too, and the App Store has thousands more from Flathub.</p>
""")
office = fold(6, "coral", "office", """
<h2 id="office-h">Ready for school and work</h2>
<p class="lead">Letters, spreadsheets and presentations from the first minute, also without internet. LibreOffice is part of the system and opens Word, Excel and PowerPoint files.</p>
<div class="shot"><img src="img/office.webp" width="1920" height="1080" alt="A Word letter open in LibreOffice Writer on the NSR 1 desktop" loading="lazy"></div>
""")
ask = fold(7, "cobalt", "questions", f"""
<h2 id="questions-h">What people ask us</h2>
<div class="ask">
{chr(10).join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(ASKED))}
</div>
""")
end = fold(8, "dawn", "download", """
<h2 id="download-h">Coming 2027</h2>
<p class="lead">Expected mid 2027. The download will be on this page. Until then we show how it grows on Instagram.</p>
<a class="follow" href="https://www.instagram.com/nisulrocks_studios/" rel="noopener">Follow on Instagram</a>
<footer>
<p>NSR 1 “Rocks” is developed by NS, Nisulrocks Studios. It is based on Fedora Linux, and neither made nor endorsed by the Fedora Project.</p>
<p>Fedora, Linux, Linux Mint, COSMIC, Firefox, LibreOffice, Flathub, Steam, Proton, Heroic, Wine, Windows, Word, Excel, PowerPoint, Raspberry Pi and the names of the games are names that belong to their owners.</p>
<p><a href="https://github.com/Nisulrocks/nsr-source">Source code of the open source parts</a></p>
</footer>
""")
DOCK = [("look", "Preview", "Look"), ("layers", "Layers", "Layers"), ("windows", "Sheets", "Windows"), ("speed", "Monitor", "Speed"), ("games", "Games", "Games"), ("apps", "Apps", "Apps"), ("office", "Office", "Office"), ("questions", "Welcome", "Questions"), ("download", "Store", "Download")]
TITLE = "NSR 1 by Nisulrocks Studios, coming 2027"
ABOUT = "NSR 1 (NSR1, NS-Rocks 1) by Nisulrocks Studios: a PC operating system based on Fedora Linux, with its own window system, desktop and apps. Expected mid 2027."
# For search engines: who we are, and all the ways to write the name. Only what the page itself says.
FACTS = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": HOME + "#studio", "name": "Nisulrocks Studios", "alternateName": ["NS", "Nisulrocks"], "url": HOME,
     "logo": HOME + "img/icon-180.png", "sameAs": ["https://www.instagram.com/nisulrocks_studios/"]},
    {"@type": "WebSite", "@id": HOME + "#site", "name": "NSR 1", "alternateName": ["NSR1", "NS-Rocks 1", "NSR OS"], "url": HOME, "inLanguage": "en", "publisher": {"@id": HOME + "#studio"}},
    {"@type": "WebPage", "@id": HOME, "url": HOME, "name": TITLE, "description": ABOUT, "isPartOf": {"@id": HOME + "#site"}, "primaryImageOfPage": HOME + "img/card.jpg",
     "about": {"@type": "Thing", "name": "NSR 1", "alternateName": ["NSR1", "NS-Rocks 1", "NSR OS"], "description": "An operating system for PCs, based on Fedora Linux"}},
]}
page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{TITLE}</title>
<meta name="description" content="{ABOUT}">
<link rel="canonical" href="{HOME}">
<meta name="robots" content="max-image-preview:large">
<meta name="google-site-verification" content="{GOOGLE}">
<meta name="theme-color" content="#0d1033">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{ABOUT}">
<meta property="og:site_name" content="NSR 1">
<meta property="og:type" content="website">
<meta property="og:url" content="{HOME}">
<meta property="og:image" content="{HOME}img/card.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/icon.svg" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="img/icon-180.png">
<link rel="preload" href="fonts/InterDisplay-SemiBold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{fresh("style.css")}">
<script type="application/ld+json">{json.dumps(FACTS, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
<a class="skip" href="#look">Skip to the content</a>
<main>
<section class="hero" id="top">
<canvas aria-hidden="true"></canvas>
<header class="bar">{N}<span>NSR 1</span><time id="clock"></time></header>
<div class="words">
<h1>Your old laptop, like new.</h1>
<p>NSR 1 by Nisulrocks Studios is a desktop system for your PC. Quick on modest hardware, and nice to look at.</p>
</div>
<div class="glass" tabindex="0" role="group" aria-label="Coming 2027. A piece of glass: move it with the mouse or the arrow keys.">{N}<div><strong>Coming 2027</strong><span>Expected mid 2027</span></div></div>
</section>
{look}{built}{windows}{speed}{games}{apps}{office}{ask}{end}
</main>
<nav class="dock" aria-label="Page">
{chr(10).join(f'<a href="#{i}"><img src="img/apps/{f}.svg" width="46" height="46" alt="">{n}</a>' for i, f, n in DOCK)}
</nav>
<script src="{fresh("page.js")}" defer></script>
</body>
</html>
"""
index, sitemap = HERE / "index.html", HERE / "sitemap.xml"
# The date tells search engines that something changed, so it only moves when something did.
if not sitemap.exists() or index.read_text(encoding="utf-8") != page:
    sitemap.write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>{HOME}</loc><lastmod>{date.today()}</lastmod></url>
</urlset>
""", encoding="utf-8", newline="\n")
index.write_text(page, encoding="utf-8", newline="\n")
print("index.html", len(page), "characters")
