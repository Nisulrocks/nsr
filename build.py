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
          "M0 190C190 232 400 128 690 84S1200 40 1440 164", "M0 52C290 8 450 170 770 198S1240 120 1440 36", "M0 216C260 210 440 30 760 62S1210 200 1440 96",
          "M0 84C250 40 460 60 740 172S1190 214 1440 58"]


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
<div class="peel"><div class="pin">
<div class="say"><h3>The same desktop, taken apart</h3>
<p class="lead">Menu bar, dock, widgets and windows are separate sheets. Our window system puts them together, up to 75 times a second in our test.</p></div>
<div class="apart" role="img" aria-label="The sheets of the NSR 1 desktop floating above each other: wallpaper, widgets, two windows, dock, menu bar and quick settings"><div class="sheets">
{chr(10).join(part(*p) for p in PARTS)}
</div></div>
<label class="slide" hidden><svg viewBox="0 0 28 28" aria-hidden="true"><path d="M3 17.500 14 12l11 5.500L14 23z"/></svg><input type="range" class="knob" id="apart" min="0" max="100" value="80" aria-label="Take the desktop apart"><svg viewBox="0 0 28 28" aria-hidden="true"><path d="M3 20.500 14 15l11 5.500L14 26z"/><path d="M3 14 14 8.500 25 14l-11 5.500z"/><path d="M3 7.500 14 2l11 5.500L14 13z"/></svg></label>
</div></div>
""")
# Small symbols of NSR, 16 x 16
SYMBOLS = {
    "brush": "M13.672 3.085Q11.831 3.499 9.946 4.959Q8.074 6.409 6.87 8.336L6.333 8L6.781 7.552L8.448 9.219L8 9.667L7.664 9.13Q9.591 7.926 11.041 6.054Q12.501 4.169 12.915 2.328L13.533 2.467L13.672 3.085ZM13.394 1.849Q13.463 1.833 13.533 1.833Q13.604 1.833 13.672 1.849Q13.928 1.906 14.069 2.128Q14.209 2.35 14.151 2.606Q13.675 4.723 12.042 6.83Q10.453 8.88 8.336 10.204Q8.148 10.321 7.928 10.296Q7.709 10.271 7.552 10.115L5.885 8.448Q5.729 8.291 5.704 8.072Q5.679 7.852 5.796 7.664Q7.12 5.547 9.17 3.958Q11.277 2.325 13.394 1.849Z M6.133 8.8C4.467 8.533 3.267 9.6 3.133 11C3.067 11.867 2.733 12.533 2 13C4.533 13.8 7.533 12.867 7.667 10.533 M6.033 9.425Q5.091 9.275 4.447 9.775Q3.841 10.246 3.764 11.06Q3.637 12.709 2.34 13.534L2 13L2.191 12.396Q3.963 12.956 5.502 12.352Q6.961 11.78 7.034 10.497Q7.049 10.235 7.245 10.061Q7.441 9.886 7.703 9.901Q7.965 9.916 8.139 10.112Q8.314 10.308 8.299 10.569Q8.239 11.625 7.566 12.424Q6.962 13.14 5.965 13.531Q4.009 14.299 1.809 13.604Q1.703 13.57 1.614 13.502Q1.526 13.434 1.466 13.34Q1.325 13.119 1.382 12.863Q1.439 12.607 1.66 12.466Q2.423 11.98 2.503 10.94Q2.632 9.582 3.67 8.775Q4.747 7.937 6.233 8.175Q6.492 8.216 6.646 8.429Q6.8 8.641 6.759 8.9Q6.717 9.159 6.505 9.313Q6.292 9.467 6.033 9.425Z",
    "palette": "M8 2.967Q5.915 2.967 4.441 4.441Q2.967 5.915 2.967 8Q2.967 10.085 4.441 11.559Q5.915 13.033 8 13.033Q8.407 13.033 8.48 12.91Q8.556 12.782 8.415 12.444Q7.983 11.363 8.575 10.526Q9.159 9.7 10.333 9.7L11.667 9.7Q12.356 9.7 12.68 9.311Q13.033 8.887 13.033 8Q13.033 5.875 11.562 4.416Q10.101 2.967 8 2.967ZM8 1.7Q10.622 1.7 12.454 3.517Q14.3 5.348 14.3 8Q14.3 9.346 13.653 10.122Q12.949 10.967 11.667 10.967L10.333 10.967Q9.814 10.967 9.609 11.257Q9.415 11.532 9.585 11.956Q9.97 12.882 9.57 13.557Q9.128 14.3 8 14.3Q5.39 14.3 3.545 12.455Q1.7 10.61 1.7 8Q1.7 5.39 3.545 3.545Q5.39 1.7 8 1.7Z M5.333 7.733L5.4 7.733Q5.787 7.733 6.06 8.007Q6.333 8.28 6.333 8.667Q6.333 9.053 6.06 9.327Q5.787 9.6 5.4 9.6L5.333 9.6Q4.947 9.6 4.673 9.327Q4.4 9.053 4.4 8.667Q4.4 8.28 4.673 8.007Q4.947 7.733 5.333 7.733ZM5.867 4.933L5.933 4.933Q6.32 4.933 6.593 5.207Q6.867 5.48 6.867 5.867Q6.867 6.253 6.593 6.527Q6.32 6.8 5.933 6.8L5.867 6.8Q5.48 6.8 5.207 6.527Q4.933 6.253 4.933 5.867Q4.933 5.48 5.207 5.207Q5.48 4.933 5.867 4.933ZM8.667 3.933L8.733 3.933Q9.12 3.933 9.393 4.207Q9.667 4.48 9.667 4.867Q9.667 5.253 9.393 5.527Q9.12 5.8 8.733 5.8L8.667 5.8Q8.28 5.8 8.007 5.527Q7.733 5.253 7.733 4.867Q7.733 4.48 8.007 4.207Q8.28 3.933 8.667 3.933ZM11.067 5.733L11.133 5.733Q11.52 5.733 11.793 6.007Q12.067 6.28 12.067 6.667Q12.067 7.053 11.793 7.327Q11.52 7.6 11.133 7.6L11.067 7.6Q10.68 7.6 10.407 7.327Q10.133 7.053 10.133 6.667Q10.133 6.28 10.407 6.007Q10.68 5.733 11.067 5.733Z",
    "folder": "M1.7 4.667Q1.7 3.852 2.276 3.276Q2.852 2.7 3.667 2.7L6.133 2.7Q6.996 2.7 7.581 3.285Q7.585 3.29 7.589 3.294Q7.593 3.298 7.597 3.302L8.464 4.236L8 4.667L8 4.033L12.333 4.033Q13.148 4.033 13.724 4.609Q14.3 5.185 14.3 6L14.3 11.667Q14.3 12.481 13.724 13.057Q13.148 13.633 12.333 13.633L3.667 13.633Q2.852 13.633 2.276 13.057Q1.7 12.481 1.7 11.667L1.7 4.667ZM2.967 4.667L2.967 11.667Q2.967 11.957 3.172 12.162Q3.377 12.367 3.667 12.367L12.333 12.367Q12.623 12.367 12.828 12.162Q13.033 11.957 13.033 11.667L13.033 6Q13.033 5.71 12.828 5.505Q12.623 5.3 12.333 5.3L8 5.3Q7.868 5.3 7.747 5.247Q7.626 5.194 7.536 5.098L6.669 4.164L7.133 3.733L6.685 4.181Q6.471 3.967 6.133 3.967L3.667 3.967Q3.377 3.967 3.172 4.172Q2.967 4.377 2.967 4.667Z",
    "picture": "M4.2 2.367L11.8 2.367Q12.836 2.367 13.568 3.099Q14.3 3.831 14.3 4.867L14.3 11.133Q14.3 12.169 13.568 12.901Q12.836 13.633 11.8 13.633L4.2 13.633Q3.164 13.633 2.432 12.901Q1.7 12.169 1.7 11.133L1.7 4.867Q1.7 3.831 2.432 3.099Q3.164 2.367 4.2 2.367ZM4.2 3.633Q3.689 3.633 3.328 3.995Q2.967 4.356 2.967 4.867L2.967 11.133Q2.967 11.644 3.328 12.005Q3.689 12.367 4.2 12.367L11.8 12.367Q12.311 12.367 12.672 12.005Q13.033 11.644 13.033 11.133L13.033 4.867Q13.033 4.356 12.672 3.995Q12.311 3.633 11.8 3.633L4.2 3.633Z M2.219 10.552L5.552 7.219Q5.738 7.033 6 7.033Q6.262 7.033 6.448 7.219L9.448 10.219L9 10.667L8.552 10.219L10.219 8.552Q10.4 8.371 10.655 8.367Q10.911 8.362 11.098 8.536L13.965 11.203Q14.157 11.382 14.166 11.644Q14.176 11.906 13.997 12.098Q13.818 12.29 13.556 12.3Q13.294 12.309 13.102 12.13L10.235 9.464L10.667 9L11.115 9.448L9.448 11.115Q9.262 11.3 9 11.3Q8.738 11.3 8.552 11.115L5.552 8.115L6 7.667L6.448 8.115L3.115 11.448Q2.929 11.633 2.667 11.633Q2.404 11.633 2.219 11.448Q2.033 11.262 2.033 11Q2.033 10.738 2.219 10.552Z M11.333 6C11.333 6.552 10.886 7 10.333 7C9.781 7 9.333 6.552 9.333 6C9.333 5.448 9.781 5 10.333 5C10.886 5 11.333 5.448 11.333 6Z M11.967 6Q11.967 6.677 11.488 7.155Q11.01 7.633 10.333 7.633Q9.657 7.633 9.178 7.155Q8.7 6.677 8.7 6Q8.7 5.323 9.178 4.845Q9.657 4.367 10.333 4.367Q11.01 4.367 11.488 4.845Q11.967 5.323 11.967 6ZM10.7 6Q10.7 5.848 10.593 5.741Q10.485 5.633 10.333 5.633Q10.181 5.633 10.074 5.741Q9.967 5.848 9.967 6Q9.967 6.152 10.074 6.259Q10.181 6.367 10.333 6.367Q10.485 6.367 10.593 6.259Q10.7 6.152 10.7 6Z",
    "dock": "M3.867 2.367L12.133 2.367Q13.169 2.367 13.901 3.099Q14.633 3.831 14.633 4.867L14.633 11.133Q14.633 12.169 13.901 12.901Q13.169 13.633 12.133 13.633L3.867 13.633Q2.831 13.633 2.099 12.901Q1.367 12.169 1.367 11.133L1.367 4.867Q1.367 3.831 2.099 3.099Q2.831 2.367 3.867 2.367ZM3.867 3.633Q3.356 3.633 2.995 3.995Q2.633 4.356 2.633 4.867L2.633 11.133Q2.633 11.644 2.995 12.005Q3.356 12.367 3.867 12.367L12.133 12.367Q12.644 12.367 13.005 12.005Q13.367 11.644 13.367 11.133L13.367 4.867Q13.367 4.356 13.005 3.995Q12.644 3.633 12.133 3.633L3.867 3.633Z M5 9.467L5.067 9.467Q5.481 9.467 5.774 9.76Q6.067 10.052 6.067 10.467Q6.067 10.881 5.774 11.174Q5.481 11.467 5.067 11.467L5 11.467Q4.586 11.467 4.293 11.174Q4 10.881 4 10.467Q4 10.052 4.293 9.76Q4.586 9.467 5 9.467ZM8 9.467L8.067 9.467Q8.481 9.467 8.774 9.76Q9.067 10.052 9.067 10.467Q9.067 10.881 8.774 11.174Q8.481 11.467 8.067 11.467L8 11.467Q7.586 11.467 7.293 11.174Q7 10.881 7 10.467Q7 10.052 7.293 9.76Q7.586 9.467 8 9.467ZM11 9.467L11.067 9.467Q11.481 9.467 11.774 9.76Q12.067 10.052 12.067 10.467Q12.067 10.881 11.774 11.174Q11.481 11.467 11.067 11.467L11 11.467Q10.586 11.467 10.293 11.174Q10 10.881 10 10.467Q10 10.052 10.293 9.76Q10.586 9.467 11 9.467Z",
    "lock": "M5.067 7L10.933 7C11.891 7 12.667 7.776 12.667 8.733L12.667 11.933C12.667 12.891 11.891 13.667 10.933 13.667L5.067 13.667C4.109 13.667 3.333 12.891 3.333 11.933L3.333 8.733C3.333 7.776 4.109 7 5.067 7Z M5.067 6.367L10.933 6.367Q11.914 6.367 12.607 7.06Q13.3 7.753 13.3 8.733L13.3 11.933Q13.3 12.914 12.607 13.607Q11.914 14.3 10.933 14.3L5.067 14.3Q4.086 14.3 3.393 13.607Q2.7 12.914 2.7 11.933L2.7 8.733Q2.7 7.753 3.393 7.06Q4.086 6.367 5.067 6.367ZM5.067 7.633Q4.611 7.633 4.289 7.956Q3.967 8.278 3.967 8.733L3.967 11.933Q3.967 12.389 4.289 12.711Q4.611 13.033 5.067 13.033L10.933 13.033Q11.389 13.033 11.711 12.711Q12.033 12.389 12.033 11.933L12.033 8.733Q12.033 8.278 11.711 7.956Q11.389 7.633 10.933 7.633L5.067 7.633Z M4.7 7L4.7 5.2Q4.7 3.833 5.667 2.867Q6.633 1.9 8 1.9Q9.367 1.9 10.333 2.867Q11.3 3.833 11.3 5.2L11.3 7Q11.3 7.262 11.115 7.448Q10.929 7.633 10.667 7.633Q10.404 7.633 10.219 7.448Q10.033 7.262 10.033 7L10.033 5.2Q10.033 4.358 9.438 3.762Q8.842 3.167 8 3.167Q7.158 3.167 6.562 3.762Q5.967 4.358 5.967 5.2L5.967 7Q5.967 7.262 5.781 7.448Q5.596 7.633 5.333 7.633Q5.071 7.633 4.885 7.448Q4.7 7.262 4.7 7Z",
    "clock": "M14.3 8Q14.3 10.61 12.455 12.455Q10.61 14.3 8 14.3Q5.39 14.3 3.545 12.455Q1.7 10.61 1.7 8Q1.7 5.39 3.545 3.545Q5.39 1.7 8 1.7Q10.61 1.7 12.455 3.545Q14.3 5.39 14.3 8ZM13.033 8Q13.033 5.915 11.559 4.441Q10.085 2.967 8 2.967Q5.915 2.967 4.441 4.441Q2.967 5.915 2.967 8Q2.967 10.085 4.441 11.559Q5.915 13.033 8 13.033Q10.085 13.033 11.559 11.559Q13.033 10.085 13.033 8Z M8.633 4.667L8.633 8.2L8 8.2L8.314 7.65L10.648 8.983Q10.875 9.114 10.944 9.367Q11.013 9.62 10.883 9.848Q10.753 10.075 10.5 10.144Q10.247 10.213 10.019 10.083L7.686 8.75Q7.538 8.665 7.452 8.518Q7.367 8.37 7.367 8.2L7.367 4.667Q7.367 4.404 7.552 4.219Q7.738 4.033 8 4.033Q8.262 4.033 8.448 4.219Q8.633 4.404 8.633 4.667Z",
    "moon": "M13.333 9.467C11.416 9.993 9.363 9.449 7.957 8.043C6.551 6.637 6.007 4.584 6.533 2.667C3.952 3.375 2.247 5.83 2.486 8.496C2.724 11.162 4.838 13.276 7.504 13.514C10.17 13.753 12.625 12.048 13.333 9.467Z M13.501 10.077Q11.898 10.517 10.291 10.092Q8.684 9.666 7.509 8.491Q6.334 7.316 5.908 5.709Q5.483 4.102 5.923 2.499L6.533 2.667L6.701 3.277Q4.986 3.748 3.972 5.208Q2.958 6.669 3.117 8.44Q3.275 10.21 4.532 11.468Q5.79 12.725 7.56 12.883Q9.331 13.042 10.792 12.028Q12.252 11.014 12.723 9.299L13.333 9.467L13.501 10.077ZM13.166 8.856Q13.248 8.833 13.333 8.833Q13.419 8.833 13.501 8.856Q13.754 8.925 13.884 9.153Q14.014 9.381 13.944 9.634Q13.352 11.792 11.514 13.068Q9.676 14.344 7.448 14.145Q5.219 13.946 3.637 12.363Q2.054 10.781 1.855 8.552Q1.656 6.324 2.932 4.486Q4.208 2.648 6.366 2.056Q6.448 2.033 6.533 2.033Q6.619 2.033 6.701 2.056Q6.954 2.125 7.084 2.353Q7.214 2.581 7.144 2.834Q6.795 4.108 7.133 5.385Q7.471 6.661 8.405 7.595Q9.339 8.529 10.615 8.867Q11.892 9.205 13.166 8.856Z",
    "home": "M2.243 6.996L7.576 2.196Q7.757 2.033 8 2.033Q8.243 2.033 8.424 2.196L13.757 6.996Q13.952 7.171 13.966 7.433Q13.98 7.695 13.804 7.89Q13.629 8.085 13.367 8.099Q13.105 8.113 12.91 7.937L7.576 3.137L8 2.667L8.424 3.137L3.09 7.937Q2.895 8.113 2.633 8.099Q2.371 8.085 2.196 7.89Q2.02 7.695 2.034 7.433Q2.048 7.171 2.243 6.996ZM4.633 6.467L4.633 12.667Q4.633 12.833 4.8 12.833L11.2 12.833Q11.367 12.833 11.367 12.667L11.367 6.467Q11.367 6.204 11.552 6.019Q11.738 5.833 12 5.833Q12.262 5.833 12.448 6.019Q12.633 6.204 12.633 6.467L12.633 12.667Q12.633 13.26 12.214 13.68Q11.794 14.1 11.2 14.1L4.8 14.1Q4.206 14.1 3.786 13.68Q3.367 13.26 3.367 12.667L3.367 6.467Q3.367 6.204 3.552 6.019Q3.738 5.833 4 5.833Q4.262 5.833 4.448 6.019Q4.633 6.204 4.633 6.467ZM6.033 13.333L6.033 9.867Q6.033 9.604 6.219 9.419Q6.404 9.233 6.667 9.233L9.333 9.233Q9.596 9.233 9.781 9.419Q9.967 9.604 9.967 9.867L9.967 13.333Q9.967 13.596 9.781 13.781Q9.596 13.967 9.333 13.967Q9.071 13.967 8.885 13.781Q8.7 13.596 8.7 13.333L8.7 9.867L9.333 9.867L9.333 10.5L6.667 10.5L6.667 9.867L7.3 9.867L7.3 13.333Q7.3 13.596 7.115 13.781Q6.929 13.967 6.667 13.967Q6.404 13.967 6.219 13.781Q6.033 13.596 6.033 13.333Z",
    "display": "M3.667 2.033L12.333 2.033Q13.286 2.033 13.96 2.707Q14.633 3.381 14.633 4.333L14.633 9.333Q14.633 10.286 13.96 10.96Q13.286 11.633 12.333 11.633L3.667 11.633Q2.714 11.633 2.04 10.96Q1.367 10.286 1.367 9.333L1.367 4.333Q1.367 3.381 2.04 2.707Q2.714 2.033 3.667 2.033ZM3.667 3.3Q3.239 3.3 2.936 3.603Q2.633 3.905 2.633 4.333L2.633 9.333Q2.633 9.761 2.936 10.064Q3.239 10.367 3.667 10.367L12.333 10.367Q12.761 10.367 13.064 10.064Q13.367 9.761 13.367 9.333L13.367 4.333Q13.367 3.905 13.064 3.603Q12.761 3.3 12.333 3.3L3.667 3.3Z M8.633 11L8.633 13.333Q8.633 13.596 8.448 13.781Q8.262 13.967 8 13.967Q7.738 13.967 7.552 13.781Q7.367 13.596 7.367 13.333L7.367 11Q7.367 10.738 7.552 10.552Q7.738 10.367 8 10.367Q8.262 10.367 8.448 10.552Q8.633 10.738 8.633 11ZM5.667 12.9L10.333 12.9Q10.596 12.9 10.781 13.085Q10.967 13.271 10.967 13.533Q10.967 13.796 10.781 13.981Q10.596 14.167 10.333 14.167L5.667 14.167Q5.404 14.167 5.219 13.981Q5.033 13.796 5.033 13.533Q5.033 13.271 5.219 13.085Q5.404 12.9 5.667 12.9Z",
    "document": "M4.8 1.567L9 1.567Q9.126 1.567 9.242 1.615Q9.359 1.663 9.448 1.752L12.648 4.952Q12.737 5.041 12.785 5.158Q12.833 5.274 12.833 5.4L12.833 12.533Q12.833 13.348 12.257 13.924Q11.681 14.5 10.867 14.5L4.8 14.5Q3.985 14.5 3.409 13.924Q2.833 13.348 2.833 12.533L2.833 3.533Q2.833 2.719 3.409 2.143Q3.985 1.567 4.8 1.567ZM4.8 2.833Q4.51 2.833 4.305 3.038Q4.1 3.243 4.1 3.533L4.1 12.533Q4.1 12.823 4.305 13.028Q4.51 13.233 4.8 13.233L10.867 13.233Q11.157 13.233 11.362 13.028Q11.567 12.823 11.567 12.533L11.567 5.4L12.2 5.4L11.752 5.848L8.552 2.648L9 2.2L9 2.833L4.8 2.833ZM9.5 2.333L9.5 5.533L8.867 5.533L8.867 4.9L12.067 4.9Q12.329 4.9 12.515 5.085Q12.7 5.271 12.7 5.533Q12.7 5.796 12.515 5.981Q12.329 6.167 12.067 6.167L8.867 6.167Q8.604 6.167 8.419 5.981Q8.233 5.796 8.233 5.533L8.233 2.333Q8.233 2.071 8.419 1.885Q8.604 1.7 8.867 1.7Q9.129 1.7 9.315 1.885Q9.5 2.071 9.5 2.333ZM5.8 7.833L9.8 7.833Q10.062 7.833 10.248 8.019Q10.433 8.204 10.433 8.467Q10.433 8.729 10.248 8.915Q10.062 9.1 9.8 9.1L5.8 9.1Q5.538 9.1 5.352 8.915Q5.167 8.729 5.167 8.467Q5.167 8.204 5.352 8.019Q5.538 7.833 5.8 7.833ZM5.8 10.167L9.8 10.167Q10.062 10.167 10.248 10.352Q10.433 10.538 10.433 10.8Q10.433 11.062 10.248 11.248Q10.062 11.433 9.8 11.433L5.8 11.433Q5.538 11.433 5.352 11.248Q5.167 11.062 5.167 10.8Q5.167 10.538 5.352 10.352Q5.538 10.167 5.8 10.167Z",
    "download": "M8.7 2.667L8.7 10Q8.7 10.29 8.495 10.495Q8.29 10.7 8 10.7Q7.71 10.7 7.505 10.495Q7.3 10.29 7.3 10L7.3 2.667Q7.3 2.377 7.505 2.172Q7.71 1.967 8 1.967Q8.29 1.967 8.495 2.172Q8.7 2.377 8.7 2.667ZM5.495 6.705L8.495 9.705L8 10.2L7.505 9.705L10.505 6.705Q10.71 6.5 11 6.5Q11.29 6.5 11.495 6.705Q11.7 6.91 11.7 7.2Q11.7 7.49 11.495 7.695L8.495 10.695Q8.29 10.9 8 10.9Q7.71 10.9 7.505 10.695L4.505 7.695Q4.3 7.49 4.3 7.2Q4.3 6.91 4.505 6.705Q4.71 6.5 5 6.5Q5.29 6.5 5.495 6.705ZM3 12.433L13 12.433Q13.29 12.433 13.495 12.638Q13.7 12.843 13.7 13.133Q13.7 13.423 13.495 13.628Q13.29 13.833 13 13.833L3 13.833Q2.71 13.833 2.505 13.628Q2.3 13.423 2.3 13.133Q2.3 12.843 2.505 12.638Q2.71 12.433 3 12.433Z",
    "music": "M5.367 11.667L5.367 4Q5.367 3.774 5.51 3.598Q5.654 3.423 5.876 3.379L12.542 2.046Q12.8 1.994 13.018 2.14Q13.236 2.285 13.288 2.542Q13.294 2.573 13.297 2.604Q13.3 2.635 13.3 2.667L13.3 10.333Q13.3 10.596 13.115 10.781Q12.929 10.967 12.667 10.967Q12.404 10.967 12.219 10.781Q12.033 10.596 12.033 10.333L12.033 2.667L12.667 2.667L12.791 3.288L6.124 4.621L6 4L6.633 4L6.633 11.667Q6.633 11.929 6.448 12.115Q6.262 12.3 6 12.3Q5.738 12.3 5.552 12.115Q5.367 11.929 5.367 11.667Z M6.133 11.667C6.133 12.55 5.417 13.267 4.533 13.267C3.65 13.267 2.933 12.55 2.933 11.667C2.933 10.783 3.65 10.067 4.533 10.067C5.417 10.067 6.133 10.783 6.133 11.667Z M6.767 11.667Q6.767 12.592 6.113 13.246Q5.458 13.9 4.533 13.9Q3.608 13.9 2.954 13.246Q2.3 12.592 2.3 11.667Q2.3 10.742 2.954 10.087Q3.608 9.433 4.533 9.433Q5.458 9.433 6.113 10.087Q6.767 10.742 6.767 11.667ZM5.5 11.667Q5.5 11.266 5.217 10.983Q4.934 10.7 4.533 10.7Q4.133 10.7 3.85 10.983Q3.567 11.266 3.567 11.667Q3.567 12.067 3.85 12.35Q4.133 12.633 4.533 12.633Q4.934 12.633 5.217 12.35Q5.5 12.067 5.5 11.667Z M12.8 10.333C12.8 11.217 12.084 11.933 11.2 11.933C10.316 11.933 9.6 11.217 9.6 10.333C9.6 9.45 10.316 8.733 11.2 8.733C12.084 8.733 12.8 9.45 12.8 10.333Z M13.433 10.333Q13.433 11.258 12.779 11.913Q12.125 12.567 11.2 12.567Q10.275 12.567 9.621 11.913Q8.967 11.258 8.967 10.333Q8.967 9.408 9.621 8.754Q10.275 8.1 11.2 8.1Q12.125 8.1 12.779 8.754Q13.433 9.408 13.433 10.333ZM12.167 10.333Q12.167 9.933 11.884 9.65Q11.6 9.367 11.2 9.367Q10.8 9.367 10.516 9.65Q10.233 9.933 10.233 10.333Q10.233 10.734 10.516 11.017Q10.8 11.3 11.2 11.3Q11.6 11.3 11.884 11.017Q12.167 10.734 12.167 10.333Z",
    "film": "M3.733 2.7L12.267 2.7Q13.247 2.7 13.94 3.393Q14.633 4.086 14.633 5.067L14.633 10.933Q14.633 11.914 13.94 12.607Q13.247 13.3 12.267 13.3L3.733 13.3Q2.753 13.3 2.06 12.607Q1.367 11.914 1.367 10.933L1.367 5.067Q1.367 4.086 2.06 3.393Q2.753 2.7 3.733 2.7ZM3.733 3.967Q3.278 3.967 2.956 4.289Q2.633 4.611 2.633 5.067L2.633 10.933Q2.633 11.389 2.956 11.711Q3.278 12.033 3.733 12.033L12.267 12.033Q12.722 12.033 13.044 11.711Q13.367 11.389 13.367 10.933L13.367 5.067Q13.367 4.611 13.044 4.289Q12.722 3.967 12.267 3.967L3.733 3.967Z M5.367 3.333L5.367 12.667Q5.367 12.901 5.201 13.067Q5.035 13.233 4.8 13.233Q4.565 13.233 4.399 13.067Q4.233 12.901 4.233 12.667L4.233 3.333Q4.233 3.099 4.399 2.933Q4.565 2.767 4.8 2.767Q5.035 2.767 5.201 2.933Q5.367 3.099 5.367 3.333ZM11.767 3.333L11.767 12.667Q11.767 12.901 11.601 13.067Q11.435 13.233 11.2 13.233Q10.965 13.233 10.799 13.067Q10.633 12.901 10.633 12.667L10.633 3.333Q10.633 3.099 10.799 2.933Q10.965 2.767 11.2 2.767Q11.435 2.767 11.601 2.933Q11.767 3.099 11.767 3.333ZM2 5.9L4.8 5.9Q5.035 5.9 5.201 6.066Q5.367 6.232 5.367 6.467Q5.367 6.701 5.201 6.867Q5.035 7.033 4.8 7.033L2 7.033Q1.765 7.033 1.599 6.867Q1.433 6.701 1.433 6.467Q1.433 6.232 1.599 6.066Q1.765 5.9 2 5.9ZM2 8.967L4.8 8.967Q5.035 8.967 5.201 9.133Q5.367 9.299 5.367 9.533Q5.367 9.768 5.201 9.934Q5.035 10.1 4.8 10.1L2 10.1Q1.765 10.1 1.599 9.934Q1.433 9.768 1.433 9.533Q1.433 9.299 1.599 9.133Q1.765 8.967 2 8.967ZM11.2 5.9L14 5.9Q14.235 5.9 14.401 6.066Q14.567 6.232 14.567 6.467Q14.567 6.701 14.401 6.867Q14.235 7.033 14 7.033L11.2 7.033Q10.965 7.033 10.799 6.867Q10.633 6.701 10.633 6.467Q10.633 6.232 10.799 6.066Q10.965 5.9 11.2 5.9ZM11.2 8.967L14 8.967Q14.235 8.967 14.401 9.133Q14.567 9.299 14.567 9.533Q14.567 9.768 14.401 9.934Q14.235 10.1 14 10.1L11.2 10.1Q10.965 10.1 10.799 9.934Q10.633 9.768 10.633 9.533Q10.633 9.299 10.799 9.133Q10.965 8.967 11.2 8.967Z",
    "search": "M11.833 7Q11.833 9.002 10.418 10.418Q9.002 11.833 7 11.833Q4.998 11.833 3.582 10.418Q2.167 9.002 2.167 7Q2.167 4.998 3.582 3.582Q4.998 2.167 7 2.167Q9.002 2.167 10.418 3.582Q11.833 4.998 11.833 7ZM10.567 7Q10.567 5.523 9.522 4.478Q8.477 3.433 7 3.433Q5.523 3.433 4.478 4.478Q3.433 5.523 3.433 7Q3.433 8.477 4.478 9.522Q5.523 10.567 7 10.567Q8.477 10.567 9.522 9.522Q10.567 8.477 10.567 7Z M10.648 9.752L13.781 12.886Q13.967 13.071 13.967 13.333Q13.967 13.596 13.781 13.781Q13.596 13.967 13.333 13.967Q13.071 13.967 12.886 13.781L9.752 10.648Q9.567 10.462 9.567 10.2Q9.567 9.938 9.752 9.752Q9.938 9.567 10.2 9.567Q10.462 9.567 10.648 9.752Z",
    "wifi": "M1.296 5.809Q2.678 4.487 4.446 3.792Q6.156 3.119 8 3.119Q9.844 3.119 11.554 3.792Q13.322 4.487 14.704 5.809Q14.894 5.99 14.9 6.253Q14.906 6.515 14.724 6.704Q14.543 6.894 14.281 6.9Q14.019 6.906 13.829 6.724Q12.626 5.574 11.091 4.97Q9.604 4.386 8 4.386Q6.396 4.386 4.909 4.97Q3.374 5.574 2.171 6.724Q1.981 6.906 1.719 6.9Q1.457 6.894 1.276 6.704Q1.094 6.515 1.1 6.253Q1.106 5.99 1.296 5.809ZM3.568 8.203Q5.441 6.458 8 6.458Q10.559 6.458 12.432 8.203Q12.624 8.382 12.633 8.644Q12.642 8.907 12.463 9.098Q12.284 9.29 12.022 9.3Q11.76 9.309 11.568 9.13Q10.061 7.725 8 7.725Q5.939 7.725 4.432 9.13Q4.24 9.309 3.978 9.3Q3.716 9.29 3.537 9.098Q3.358 8.907 3.367 8.644Q3.376 8.382 3.568 8.203ZM5.711 10.461Q6.689 9.587 8 9.587Q9.311 9.587 10.289 10.461Q10.484 10.636 10.499 10.898Q10.514 11.16 10.339 11.356Q10.164 11.551 9.902 11.566Q9.64 11.58 9.444 11.405Q8.828 10.854 8 10.854Q7.172 10.854 6.556 11.405Q6.36 11.58 6.098 11.566Q5.836 11.551 5.661 11.356Q5.486 11.16 5.501 10.898Q5.516 10.636 5.711 10.461Z M8.867 12.933C8.867 13.412 8.479 13.8 8 13.8C7.521 13.8 7.133 13.412 7.133 12.933C7.133 12.455 7.521 12.067 8 12.067C8.479 12.067 8.867 12.455 8.867 12.933Z",
    "sound-3": "M2 6.467L4.2 6.467L7.333 3.8L7.333 12.2L4.2 9.533L2 9.533Z M2 5.833L4.2 5.833L4.2 6.467L3.79 5.984L6.923 3.318Q7.123 3.148 7.384 3.169Q7.646 3.19 7.816 3.39Q7.889 3.475 7.928 3.581Q7.967 3.687 7.967 3.8L7.967 12.2Q7.967 12.462 7.781 12.648Q7.596 12.833 7.333 12.833Q7.221 12.833 7.115 12.794Q7.009 12.755 6.923 12.682L3.79 10.016L4.2 9.533L4.2 10.167L2 10.167Q1.738 10.167 1.552 9.981Q1.367 9.796 1.367 9.533L1.367 6.467Q1.367 6.204 1.552 6.019Q1.738 5.833 2 5.833ZM2 7.1L2 6.467L2.633 6.467L2.633 9.533L2 9.533L2 8.9L4.2 8.9Q4.313 8.9 4.419 8.939Q4.525 8.978 4.61 9.051L7.744 11.718L7.333 12.2L6.7 12.2L6.7 3.8L7.333 3.8L7.744 4.282L4.61 6.949Q4.525 7.022 4.419 7.061Q4.313 7.1 4.2 7.1L2 7.1Z M10.01 5.917Q10.792 6.812 10.792 8Q10.792 9.188 10.01 10.083Q9.838 10.281 9.576 10.299Q9.314 10.316 9.117 10.144Q8.919 9.971 8.901 9.709Q8.884 9.448 9.056 9.25Q9.525 8.713 9.525 8Q9.525 7.287 9.056 6.75Q8.884 6.552 8.901 6.291Q8.919 6.029 9.117 5.856Q9.314 5.684 9.576 5.701Q9.838 5.719 10.01 5.917ZM11.8 4.239Q13.263 5.835 13.263 8Q13.263 10.165 11.8 11.761Q11.623 11.955 11.361 11.966Q11.099 11.977 10.905 11.8Q10.712 11.623 10.701 11.361Q10.689 11.099 10.866 10.905Q11.996 9.672 11.996 8Q11.996 6.328 10.866 5.095Q10.689 4.901 10.701 4.639Q10.712 4.377 10.905 4.2Q11.099 4.023 11.361 4.034Q11.623 4.045 11.8 4.239ZM13.6 2.705Q15.66 4.952 15.66 8Q15.66 11.048 13.6 13.295Q13.423 13.488 13.161 13.499Q12.899 13.511 12.705 13.333Q12.512 13.156 12.501 12.894Q12.489 12.632 12.667 12.439Q14.394 10.555 14.394 8Q14.394 5.445 12.667 3.561Q12.489 3.368 12.501 3.106Q12.512 2.844 12.705 2.667Q12.899 2.489 13.161 2.501Q13.423 2.512 13.6 2.705Z",
    "left": "M10.209 4.209L5.875 8.542L5.333 8L5.875 7.458L10.209 11.791Q10.433 12.016 10.433 12.333Q10.433 12.651 10.209 12.875Q9.984 13.1 9.667 13.1Q9.349 13.1 9.125 12.875L4.791 8.542Q4.567 8.318 4.567 8Q4.567 7.682 4.791 7.458L9.125 3.125Q9.349 2.9 9.667 2.9Q9.984 2.9 10.209 3.125Q10.433 3.349 10.433 3.667Q10.433 3.984 10.209 4.209Z",
    "right": "M6.875 3.125L11.209 7.458Q11.433 7.682 11.433 8Q11.433 8.318 11.209 8.542L6.875 12.875Q6.651 13.1 6.333 13.1Q6.016 13.1 5.791 12.875Q5.567 12.651 5.567 12.333Q5.567 12.016 5.791 11.791L10.125 7.458L10.667 8L10.125 8.542L5.791 4.209Q5.567 3.984 5.567 3.667Q5.567 3.349 5.791 3.125Q6.016 2.9 6.333 2.9Q6.651 2.9 6.875 3.125Z",
    "minus": "M3.333 7.233L12.667 7.233Q12.984 7.233 13.209 7.458Q13.433 7.682 13.433 8Q13.433 8.318 13.209 8.542Q12.984 8.767 12.667 8.767L3.333 8.767Q3.016 8.767 2.791 8.542Q2.567 8.318 2.567 8Q2.567 7.682 2.791 7.458Q3.016 7.233 3.333 7.233Z",
    "close": "M4.613 3.387L12.613 11.387Q12.867 11.641 12.867 12Q12.867 12.359 12.613 12.613Q12.359 12.867 12 12.867Q11.641 12.867 11.387 12.613L3.387 4.613Q3.133 4.359 3.133 4Q3.133 3.641 3.387 3.387Q3.641 3.133 4 3.133Q4.359 3.133 4.613 3.387ZM12.613 4.613L4.613 12.613Q4.359 12.867 4 12.867Q3.641 12.867 3.387 12.613Q3.133 12.359 3.133 12Q3.133 11.641 3.387 11.387L11.387 3.387Q11.641 3.133 12 3.133Q12.359 3.133 12.613 3.387Q12.867 3.641 12.867 4Q12.867 4.359 12.613 4.613Z",
    "win-maximize": "M5.4 2.967L10.6 2.967Q11.608 2.967 12.321 3.679Q13.033 4.392 13.033 5.4L13.033 10.6Q13.033 11.608 12.321 12.321Q11.608 13.033 10.6 13.033L5.4 13.033Q4.392 13.033 3.679 12.321Q2.967 11.608 2.967 10.6L2.967 5.4Q2.967 4.392 3.679 3.679Q4.392 2.967 5.4 2.967ZM5.4 4.367Q4.972 4.367 4.669 4.669Q4.367 4.972 4.367 5.4L4.367 10.6Q4.367 11.028 4.669 11.331Q4.972 11.633 5.4 11.633L10.6 11.633Q11.028 11.633 11.331 11.331Q11.633 11.028 11.633 10.6L11.633 5.4Q11.633 4.972 11.331 4.669Q11.028 4.367 10.6 4.367L5.4 4.367Z",
}


def symbol(name):
    return f'<svg class="sy" viewBox="0 0 16 16" aria-hidden="true"><path d="{SYMBOLS[name]}"/></svg>'


def folder(name, kind="folder"):
    return f'<button type="button" class="folder" data-kind="{kind}"><i></i><span>{name}</span></button>'


SIDE = [("clock", "Recent"), ("home", "Home"), ("display", "Desktop"), ("document", "Documents"), ("download", "Downloads"), ("picture", "Pictures"), ("music", "Music"), ("film", "Videos")]
HOME_FOLDERS = [("Desktop", "desktop"), ("Documents", "documents"), ("Downloads", "download"), ("Music", "music"), ("Pictures", "pictures"), ("Projects", "folder"), ("Public", "public"), ("Videos", "videos")]
TABS = [("looks", "brush", "Looks"), ("colours", "palette", "Colours"), ("folders", "folder", "Folders"), ("wallpaper", "picture", "Wallpaper"), ("glass", "moon", "Glass"), ("dock", "dock", "Dock"), ("widgets", "clock", "Widgets"), ("lock", "lock", "Lock screen")]
RINGS = [("Processor", 12, "#0a84ff"), ("Memory", 34, "#30d158"), ("Disk", 29, "#ff9f0a")]


def ring(name, n, colour):
    return f'<div><svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="20"/><circle cx="24" cy="24" r="20" pathLength="100" stroke="{colour}" stroke-dasharray="{n} 100"/><text x="24" y="28.500">{n}</text></svg>{name}</div>'


yours = fold(1, "own", "yours", f"""
<h2 id="yours-h">Make it yours</h2>
<p class="lead">This desktop is a small model in your browser, but the settings are the real ones. Change what you like. Click a folder to give it a colour and a symbol of its own.</p>
<noscript><p class="lead">This part needs JavaScript.</p></noscript>
<p class="shared" role="status" hidden></p>
<div class="try" hidden>
<div class="stage" data-dark="1" data-glass="0" data-side="0">
<canvas class="wall"></canvas><canvas class="wall"></canvas>
<div class="desk">{folder("Holiday")}{folder("Projects")}{folder("Work")}</div>
<div class="win pane"><header>{symbol("left")}{symbol("right")}<b>Home</b><span>{symbol("minus")}{symbol("win-maximize")}{symbol("close")}</span></header>
<ul>{"".join(f'<li{" class=on" if n == "Home" else ""}>{symbol(s)}{n}</li>' for s, n in SIDE)}</ul>
<div class="files">{"".join(folder(n, k) for n, k in HOME_FOLDERS)}</div></div>
<div class="wids"><div class="pane" data-w="1"><strong class="time"></strong><span class="date"></span></div><div class="pane hands" data-w="2"><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="46"/>{"".join(f'<path d="M50 8v5" transform="rotate({a} 50 50)"/>' for a in range(0, 360, 30))}<path class="h" d="M50 52V28"/><path class="m" d="M50 54V15"/><circle class="dot" cx="50" cy="50" r="3"/></svg><span class="date"></span></div>
<div class="pane cal" data-w="3"></div><div class="pane rings" data-w="4">{"".join(ring(*x) for x in RINGS)}</div><div class="pane todo" data-w="5"><b>To Do</b><span>Book the train</span><span>Water the plants</span></div></div>
<div class="mbar pane">{N}<b>Files</b><span>{symbol("search")}{symbol("wifi")}{symbol("sound-3")}<i class="when"></i></span></div>
<div class="mdock pane">{"".join(f'<img src="img/apps/{a}.svg" alt="" width="52" height="52" draggable="false">' for a in ("Apps", "Files", "Office", "TextEditor", "Terminal", "Games", "Store", "Settings"))}</div>
<button type="button" class="lock" aria-label="Back to the desktop" hidden><span class="face"></span><span class="date"></span><span class="line"></span></button>
</div>
<div class="panel">
<div class="tabs" role="tablist" aria-label="Settings">{"".join(f'<button type="button" role="tab" id="t-{i}" aria-controls="p-{i}" aria-selected="{"true" if k == 0 else "false"}"{"" if k == 0 else " tabindex=-1"}>{symbol(s)}{n}</button>' for k, (i, s, n) in enumerate(TABS))}</div>
{"".join(f'<div class="page" role="tabpanel" id="p-{i}" aria-labelledby="t-{i}"{"" if k == 0 else " hidden"}></div>' for k, (i, s, n) in enumerate(TABS))}
</div>
</div>
<div class="take" hidden><label>Name of your look<input type="text" id="called" maxlength="24" placeholder="My look" autocomplete="off" spellcheck="false"></label><button type="button" id="copy">Copy link</button><p class="small">The whole look is in the link itself; nothing is sent to us or saved. Whoever opens it sees your look here, and NSR 1 can put it on: Settings, Looks, “From a code”.</p>
<p class="small">Wallpapers from a word, accent and folder colours come out here as they do in NSR 1. The glass is simpler: a web page cannot bend light the way the desktop does. NSR 1 has more, like looks that change in the evening, your own words in the screen saver, photos and notes on the desktop.</p></div>
""")
built = fold(2, "night", "layers", f"""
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
windows = fold(3, "violet", "windows", f"""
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
speed = fold(4, "orchid", "speed", f"""
<h2 id="speed-h">Password in, desktop there</h2>
<p class="lead">The time from pressing Enter on the login screen to a desktop you can use.</p>
<dl class="race" id="race">
{chr(10).join(f'<div class="{c}" style="--t:{t}"><dt>{n}</dt><dd data-t="{t}">{t} s</dd><i></i></div>' for n, t, c in RACE)}
</dl>
<button id="run" type="button" hidden>Run it in real time</button>
<p class="small">Our own measurement on 26 December 2026: cold start, the same virtual machine for all three, 2 processor cores, 2 GB of memory, no graphics card. Reaching the login screen takes about as long on all of them. With six apps open, NSR 1 used 730 MB of memory, Mint Cinnamon 1,282 MB and Mint Xfce 1,028 MB.</p>
""")
games = fold(5, "magenta", "games", """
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
apps = fold(6, "rose", "apps", f"""
<h2 id="apps-h">Fourteen apps of our own</h2>
<p class="lead">Written in Rust and made for this desktop. We timed six of them: opened a second time, the window was finished after 0.17 seconds on average.</p>
<ul class="apps">
{chr(10).join(f'<li><img src="img/apps/{f}.svg" width="98" height="98" alt="" loading="lazy">{n}</li>' for f, n in APPS)}
</ul>
<p class="lead">Firefox is there too, and the App Store has thousands more from Flathub.</p>
""")
office = fold(7, "coral", "office", """
<h2 id="office-h">Ready for school and work</h2>
<p class="lead">Letters, spreadsheets and presentations from the first minute, also without internet. LibreOffice is part of the system and opens Word, Excel and PowerPoint files.</p>
<div class="shot"><img src="img/office.webp" width="1920" height="1080" alt="A Word letter open in LibreOffice Writer on the NSR 1 desktop" loading="lazy"></div>
""")
ask = fold(8, "cobalt", "questions", f"""
<h2 id="questions-h">What people ask us</h2>
<div class="ask">
{chr(10).join(f'<details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(ASKED))}
</div>
""")
end = fold(9, "dawn", "download", """
<h2 id="download-h">Coming 2027</h2>
<p class="lead">Expected mid 2027. The download will be on this page. Until then we show how it grows on Instagram.</p>
<a class="follow" href="https://www.instagram.com/nisulrocks_studios/" rel="noopener">Follow on Instagram</a>
<footer>
<p>NSR 1 “Rocks” is developed by NS, Nisulrocks Studios. It is based on Fedora Linux, and neither made nor endorsed by the Fedora Project.</p>
<p>Fedora, Linux, Linux Mint, COSMIC, Firefox, LibreOffice, Flathub, Steam, Proton, Heroic, Wine, Windows, Word, Excel, PowerPoint, Raspberry Pi and the names of the games are names that belong to their owners.</p>
<p><a href="https://github.com/Nisulrocks/nsr-source">Source code of the open source parts</a></p>
</footer>
""")
DOCK = [("look", "Preview", "Look"), ("yours", "Yours", "Yours"), ("layers", "Layers", "Layers"), ("windows", "Sheets", "Windows"), ("speed", "Monitor", "Speed"), ("games", "Games", "Games"), ("apps", "Apps", "Apps"), ("office", "Office", "Office"), ("questions", "Welcome", "Questions"), ("download", "Store", "Download")]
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
{look}{yours}{built}{windows}{speed}{games}{apps}{office}{ask}{end}
</main>
<nav class="dock" aria-label="Page">
{chr(10).join(f'<a href="#{i}"><img src="img/apps/{f}.svg" width="46" height="46" alt="">{n}</a>' for i, f, n in DOCK)}
</nav>
<script src="{fresh("page.js")}" defer></script>
<script src="{fresh("look.js")}" defer></script>
<script src="{fresh("yours.js")}" defer></script>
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
