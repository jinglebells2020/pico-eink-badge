"""Ink-style wiring diagram (writes docs/wiring.svg). Render to PNG with any browser.

Ink-style wiring diagram of the Pico e-paper name badge (front + back, real part placement)."""
import random, math
random.seed(7)
S = 12                      # px per mm
W, H = 2700, 1720
FX, FY = 200, 390           # front view origin (badge top-left)
BX, BY = 1420, 390          # back view origin
INK, RED, PAPER = "#1b1a17", "#a8241c", "#f2ebdc"
HAND = "Noteworthy, 'Bradley Hand', 'Marker Felt', cursive"
TYPE = "'American Typewriter', 'Courier New', monospace"
MONO = "Menlo, 'Courier New', monospace"
out = []
def o(s): out.append(s)
def j(a=0.6): return random.uniform(-a, a)

def rect(ox, oy, x, y, w, h, sw=2.2, fill="none", r=0.0, col=INK, dash=None, passes=2):
    X, Y, Wd, Ht = ox + x*S, oy + y*S, w*S, h*S
    rr = r*S
    for p in range(passes):
        k = 1.2 if p else 0.5
        d = (f"M{X+rr+j(k):.1f},{Y+j(k):.1f} L{X+Wd-rr+j(k):.1f},{Y+j(k):.1f} "
             f"Q{X+Wd:.1f},{Y:.1f} {X+Wd+j(k):.1f},{Y+rr+j(k):.1f} L{X+Wd+j(k):.1f},{Y+Ht-rr+j(k):.1f} "
             f"Q{X+Wd:.1f},{Y+Ht:.1f} {X+Wd-rr+j(k):.1f},{Y+Ht+j(k):.1f} L{X+rr+j(k):.1f},{Y+Ht+j(k):.1f} "
             f"Q{X:.1f},{Y+Ht:.1f} {X+j(k):.1f},{Y+Ht-rr+j(k):.1f} L{X+j(k):.1f},{Y+rr+j(k):.1f} Q{X:.1f},{Y:.1f} {X+rr+j(k):.1f},{Y+j(k):.1f}Z")
        f = fill if p == 0 else "none"
        da = f' stroke-dasharray="{dash}"' if dash else ""
        o(f'<path d="{d}" fill="{f}" stroke="{col}" stroke-width="{sw if p==0 else sw*0.45}" '
          f'stroke-opacity="{1 if p==0 else 0.55}" stroke-linejoin="round"{da}/>')

def line(ax, ay, bx, by, sw=2, col=INK, dash=None):
    mx, my = (ax+bx)/2 + j(1.2), (ay+by)/2 + j(1.2)
    da = f' stroke-dasharray="{dash}"' if dash else ""
    o(f'<path d="M{ax:.1f},{ay:.1f} Q{mx:.1f},{my:.1f} {bx:.1f},{by:.1f}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"{da}/>')

def circ(cx, cy, r, sw=1.6, fill="none", col=INK):
    o(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>')

def text(x, y, s, size=26, font=HAND, anchor="start", rot=0, weight="normal", fill=INK, extra=""):
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ""
    o(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" text-anchor="{anchor}" '
      f'font-weight="{weight}" fill="{fill}"{tr}{extra}>{s}</text>')

def blob(x, y, r=5, col=INK): o(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>')

def callout(px, py, lx, ly, lines, anchor="start", size=25, col=INK):
    """Leader from the part to a short underline; text sits on the side away from the part."""
    import re
    w = max(len(re.sub(r"&[^;]+;", "x", t)) for t in lines) * size * 0.47 + 10
    sgn = 1 if anchor == "start" else -1
    blob(px, py, 4, col)
    line(px, py, lx, ly, 1.6, col)
    line(lx, ly, lx + sgn*w, ly, 1.4, col)
    n = len(lines)
    first = ly - 9 - (n-1)*(size+3) if py > ly else ly + size + 2
    for i, t in enumerate(lines):
        text(lx + sgn*6, first + i*(size+3), t, size, HAND, anchor, fill=col)

def pin_y(k): return 1.37 + (k-1)*2.54   # k = 1..20 along the badge's outer Pico edge, top to bottom

# ---------------------------------------------------------------- header
o(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
o('''<defs>
<filter id="ink" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="inkText" x="-5%" y="-20%" width="110%" height="140%">
  <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="1" seed="9" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="1.3" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="2"/>
  <feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.28  0 0 0 0 0.18  0 0 0 0.09 0"/></filter>
<radialGradient id="vig" cx="50%" cy="45%" r="75%"><stop offset="60%" stop-color="#000" stop-opacity="0"/>
  <stop offset="100%" stop-color="#5a4426" stop-opacity="0.22"/></radialGradient>
<pattern id="h1" patternUnits="userSpaceOnUse" width="9" height="9" patternTransform="rotate(45)">
  <line x1="0" y1="0" x2="0" y2="9" stroke="#1b1a17" stroke-width="1" stroke-opacity=".55"/></pattern>
<pattern id="h2" patternUnits="userSpaceOnUse" width="4.5" height="4.5" patternTransform="rotate(45)">
  <line x1="0" y1="0" x2="0" y2="4.5" stroke="#1b1a17" stroke-width="1.1" stroke-opacity=".8"/></pattern>
<pattern id="h3" patternUnits="userSpaceOnUse" width="7" height="7" patternTransform="rotate(-35)">
  <line x1="0" y1="0" x2="0" y2="7" stroke="#1b1a17" stroke-width=".9" stroke-opacity=".45"/></pattern>
<pattern id="xh" patternUnits="userSpaceOnUse" width="8" height="8" patternTransform="rotate(30)">
  <line x1="0" y1="0" x2="0" y2="8" stroke="#1b1a17" stroke-width=".8" stroke-opacity=".4"/>
  <line x1="0" y1="0" x2="8" y2="0" stroke="#1b1a17" stroke-width=".8" stroke-opacity=".4"/></pattern>
<pattern id="dots" patternUnits="userSpaceOnUse" width="5" height="5">
  <circle cx="2.5" cy="2.5" r=".7" fill="#1b1a17" fill-opacity=".35"/></pattern>
</defs>''')
o(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
o(f'<rect width="{W}" height="{H}" filter="url(#grain)"/>')
o(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')

o('<g filter="url(#inkText)">')
text(110, 118, "Pico e-Paper Name Badge", 74, HAND, weight="bold")
text(112, 172, "wiring, drawn from the real board &#8212; parts where they actually sit", 30, HAND)
text(W-110, 140, "Raspberry Pi Pico &#183; 2.13&#8221; e-paper &#183; LiPo", 30, HAND, "end")
line(110, 196, 1300, 194, 2.4)
text(FX + 42*S, FY - 132, "FRONT", 40, TYPE, "middle", weight="bold")
text(BX + 42*S, FY - 132, "BACK", 40, TYPE, "middle", weight="bold")
text(BX + 42*S, FY - 100, "(flipped left &#8596; right, like turning the card over)", 22, HAND, "middle")
o('</g>')

# ================================================================ FRONT
o('<g filter="url(#ink)">')
ox, oy = FX, FY
# perfboard strip (runs under the Pico)
rect(ox, oy, 8, 31, 76.3, 19.6, 2.2, "url(#h3)", r=0.6)
for gx in range(0, 30):
    for gy in range(7):
        x, y = 22.6 + gx*2.54, 32.6 + gy*2.54
        if x > 83.5 or y > 49.5: continue
        if 22 < x < 35.4 or 36.6 < x < 49.6 or x > 49.6: continue
        circ(ox+x*S, oy+y*S, 4.2, 1.1)
text(ox+43*S, oy+49.6*S, "20&#215;80MM", 17, TYPE, "middle", rot=180)
# Pico
rect(ox, oy, 0, 0, 21, 51, 2.6, PAPER, r=1.0)
rect(ox, oy, 0, 0, 21, 51, 0.1, "url(#h1)", r=1.0, passes=1)
for k in range(1, 21):
    y = pin_y(k)
    for x in (1.61, 19.39):
        circ(ox+x*S, oy+y*S, 9, 1.8, PAPER); circ(ox+x*S, oy+y*S, 4.5, 1.4, "url(#h2)")
# debug pads at the top (this end faces up)
for x in (7.96, 10.5, 13.04): circ(ox+x*S, oy+1.6*S, 6, 1.4, PAPER)
# raspberry
cx, cy = ox+8.6*S, oy+8.2*S
for dx, dy in ((0,0),(-14,-6),(14,-6),(-8,10),(8,10),(0,22),(-15,18),(15,18)):
    circ(cx+dx*0.8, cy+dy*0.8+6, 9, 1.4, PAPER)
o(f'<path d="M{cx-14},{cy-16} q10,-8 14,6 q4,-14 14,-6" fill="none" stroke="{INK}" stroke-width="1.6"/>')
rect(ox, oy, 6.5, 20.5, 7.2, 7.2, 2, "url(#h2)", r=0.3)          # RP2040
text(ox+10.1*S, oy+25.2*S, "RP2040", 15, TYPE, "middle", fill=PAPER)
rect(ox, oy, 9.6, 14.2, 3.2, 2.6, 1.6, "url(#h2)")               # crystal
rect(ox, oy, 12.6, 29.5, 3, 3, 1.6, "url(#h2)")                 # flash/reg
rect(ox, oy, 6.8, 35.6, 4.2, 4.2, 1.6, "url(#h2)")
rect(ox, oy, 12.2, 37.6, 3.8, 3.8, 1.8, PAPER, r=0.4); circ(ox+14.1*S, oy+39.5*S, 13, 1.8)  # BOOTSEL
text(ox+18.2*S, oy+40*S, "BOOTSEL", 13, TYPE, "middle", rot=-90)
rect(ox, oy, 6.6, 47.4, 7.8, 5.6, 2.4, "url(#h2)", r=0.6)          # micro-USB
text(ox+16.9*S, oy+10*S, "Raspberry Pi Pico &#169;2020", 15, TYPE, "start", rot=90)
# e-paper panel
rect(ox, oy, 21.5, 1.5, 59.4, 29.2, 2.6, "#f7f3e8", r=0.4)
rect(ox, oy, 23.0, 3.0, 50.8, 26.0, 1.2, "none", passes=1)
rect(ox, oy, 24.0, 4.1, 46.5, 4.4, 1.5, INK)
rect(ox, oy, 24.6, 4.8, 2.0, 3.0, 1, "#cfc8b8", passes=1)
text(ox+48.6*S, oy+7.6*S, "ALEX EXAMPLE", 40, MONO, "middle", weight="bold", fill="#f7f3e8", extra=' letter-spacing="3"')
text(ox+48.2*S, oy+16.6*S, "hardware", 38, MONO, "middle", weight="bold")
text(ox+48.2*S, oy+20.6*S, "tinkerer", 38, MONO, "middle", weight="bold")
for i, f in enumerate((False, True, False, False)):
    rect(ox, oy, 25.2 + i*1.9, 25.4, 1.3, 1.3, 1.2, INK if f else "none", passes=1)
text(ox+67.2*S, oy+26.9*S, "4.14V", 22, MONO, "end", weight="bold")
rect(ox, oy, 68.8, 24.8, 2.6, 2.6, 1.2, INK, passes=1); circ(ox+70.1*S, oy+26.1*S, 4, 0, "#f7f3e8")
line(ox+77.6*S, oy+11*S, ox+77.6*S, oy+21*S, 3, "#9b948a")
rect(ox, oy, 80.9, 8.6, 3.4, 12.6, 2, "url(#h2)", r=0.3)            # FPC wraps to the back
text(ox+85.8*S, oy+15*S, "FPC", 16, TYPE, "middle", rot=90)
# buttons
for bx_, lab in ((22.8, "A"), (37.0, "B")):
    rect(ox, oy, bx_, 32.5, 12, 12, 2.4, "#e9e2d2", r=0.5)
    for (lx, ly) in ((bx_-0.8, 34), (bx_-0.8, 42.6), (bx_+12, 34), (bx_+12, 42.6)):
        rect(ox, oy, lx, ly, 0.8, 1.2, 1.4, INK, passes=1)
    circ(ox+(bx_+6)*S, oy+38.5*S, 46, 2.4, "url(#xh)"); circ(ox+(bx_+6)*S, oy+38.5*S, 34, 1.4)
    for (cx_, cy_) in ((1.2, 33.7), (10.8, 33.7), (1.2, 43.3), (10.8, 43.3)): circ(ox+(bx_+cx_)*S, oy+cy_*S, 4, 1.2, INK)
    text(ox+(bx_+6)*S, oy+39.6*S, lab, 30, HAND, "middle", weight="bold", fill=INK)
# 6 header pins bridging perfboard and charger
for i in range(6):
    y = 34 + i*2.54
    line(ox+50.6*S, oy+y*S, ox+60.6*S, oy+y*S, 3.4)
    blob(ox+50.8*S, oy+y*S, 6); blob(ox+60.4*S, oy+y*S, 5.5)
# TP4056
rect(ox, oy, 59.6, 31.6, 24.0, 16.9, 2.6, "url(#h3)", r=0.5)
rect(ox, oy, 63.0, 34.5, 3.2, 4.2, 1.6, "url(#h2)"); rect(ox, oy, 63.0, 41.2, 3.2, 3.8, 1.6, "url(#h2)")
rect(ox, oy, 67.6, 36.4, 5.2, 5.0, 1.8, "url(#h2)")
text(ox+70.2*S, oy+35.6*S, "TP4056", 13, TYPE, "middle")
for (x, y) in ((67, 45.5), (70.5, 45.5)): rect(ox, oy, x, y, 2.4, 1.4, 1.4, PAPER, r=0.5, passes=1)
rect(ox, oy, 77.6, 35.2, 6.8, 9.2, 2.6, "url(#h2)", r=1.6)          # USB-C
circ(ox+82.2*S, oy+33.0*S, 9, 1.6, PAPER); circ(ox+82.2*S, oy+46.8*S, 9, 1.6, PAPER)
text(ox+61.6*S, oy+33.4*S, "OUT&#8722;", 12, TYPE, "start")
text(ox+61.6*S, oy+48.0*S, "OUT+", 12, TYPE, "start")
o('</g>')

# front callouts
o('<g filter="url(#inkText)">')
callout(ox+8.6*S, oy+9*S, ox+2*S, oy-66, ["Raspberry Pi Pico", "(USB end points down)"], "start", 24)
callout(ox+10.5*S, oy+52.6*S, ox+3*S, oy+57.5*S, ["micro-USB: program &amp; power"], "start", 24)
callout(ox+40*S, oy+2*S, ox+33*S, oy-42, ["2.13&#8221; e-paper, 250&#215;122 px"], "start", 24)
callout(ox+28.8*S, oy+44.5*S, ox+30*S, oy+64*S, ["button A &#8594; GP26", "previous page"], "end", 24)
callout(ox+43*S, oy+44.5*S, ox+34*S, oy+64*S, ["button B &#8594; GP27", "next page"], "start", 24)
callout(ox+55.6*S, oy+48.6*S, ox+46*S, oy+57.5*S, ["6 pins join charger to perfboard"], "start", 24)
callout(ox+81*S, oy+44.4*S, ox+80.5*S, oy+64*S, ["TP4056 charger + protection", "USB-C here charges the battery"], "end", 24)
o('</g>')

# ================================================================ BACK
ox, oy = BX, BY
o('<g filter="url(#ink)">')
# Pico (seen from underneath), right side
rect(ox, oy, 63, 0, 21, 51, 2.6, PAPER, r=1.0)
rect(ox, oy, 63, 0, 21, 51, 0.1, "url(#h1)", r=1.0, passes=1)
for k in range(1, 21):
    for x in (64.61, 82.39):
        circ(ox+x*S, oy+pin_y(k)*S, 9, 1.8, PAPER); circ(ox+x*S, oy+pin_y(k)*S, 4.5, 1.4, "url(#h2)")
for x in (70.96, 73.5, 76.04): circ(ox+x*S, oy+1.6*S, 6, 1.4, PAPER)
for (x, y) in ((71, 12), (75, 18), (70, 26), (77, 31)): circ(ox+x*S, oy+y*S, 7, 1.3)
rect(ox, oy, 69.6, 47.2, 7.8, 4.0, 1.6, "url(#h2)", r=0.6, dash="6 4")
# perfboard (back face)
rect(ox, oy, 30.6, 31.4, 51.0, 19.2, 2.2, "url(#h3)", r=0.6)
for gx in range(19):
    for gy in range(7):
        circ(ox+(32.6+gx*2.54)*S, oy+(32.8+gy*2.54)*S, 4.2, 1.1)
# battery
rect(ox, oy, 0.4, 31.8, 30.4, 19.2, 2.6, "url(#xh)", r=1.4)
rect(ox, oy, 25.6, 31.8, 5.2, 19.2, 1.8, "url(#h2)", r=0.6)        # kapton / protection end
rect(ox, oy, 3.5, 37, 19, 9.4, 1.2, PAPER, r=0.3, passes=1)
text(ox+13*S, oy+40.4*S, "LiPo 3.7 V &#183; 200 mAh", 21, HAND, "middle")
text(ox+13*S, oy+44.6*S, "402030 &#183; 0.74 Wh", 19, TYPE, "middle")
# TP4056 ghost (it is on the front, right behind the battery)
rect(ox, oy, 0.5, 31.6, 24.0, 16.9, 1.6, "none", r=0.5, dash="10 7", passes=1)
# e-paper HAT driver board
rect(ox, oy, 0, 0.5, 65.6, 30.2, 2.6, "#ece5d6", r=2.0)
rect(ox, oy, 0, 0.5, 65.6, 30.2, 0.1, "url(#h3)", r=2.0, passes=1)
rect(ox, oy, -2.6, 6.6, 6.0, 13.2, 2.0, "url(#h2)", r=0.3)          # FPC ribbon
rect(ox, oy, 3.0, 5.0, 5.8, 16.6, 2.2, PAPER, r=0.3)                 # FPC socket
for i in range(12): line(ox+4.0*S, oy+(6.2+i*1.25)*S, ox+5.6*S, oy+(6.2+i*1.25)*S, 1.2)
text(ox+1.6*S, oy+3.8*S, "Rev2.1", 18, TYPE)
text(ox+15.6*S, oy+2.2*S, "BS", 15, TYPE, "middle")
rect(ox, oy, 14.2, 2.7, 3.2, 1.4, 1.4, "none", passes=1); rect(ox, oy, 15.8, 2.9, 1.4, 1.0, 1, INK, passes=1)
text(ox+13.4*S, oy+4*S, "1", 14, TYPE, "middle"); text(ox+18.2*S, oy+4*S, "0", 14, TYPE, "middle")
for c in (13.2, 16.6):
    for r_ in range(6): rect(ox, oy, c, 8.0 + r_*2.2, 2.4, 1.2, 1.2, "url(#h2)", passes=1)
for r_ in range(3): rect(ox, oy, 20.4, 9.0 + r_*3.4, 2.6, 2.4, 1.6, INK, passes=1)
rect(ox, oy, 20.0, 19.4, 3.6, 3.0, 1.6, INK, passes=1)
rect(ox, oy, 28.6, 14.0, 5.8, 6.4, 1.8, "url(#h2)")                  # driver IC
rect(ox, oy, 22.6, 0.9, 20.6, 6.6, 2.4, PAPER, r=0.4)                # 8-pin socket
for i in range(8): rect(ox, oy, 24.0 + i*2.36, 2.2, 1.0, 3.6, 1, "none", passes=1)
# BS / interface table
tx, ty = ox+45.6*S, oy+3*S
for (a, b, c_) in ((0, 0, 0), (1, 0, 0)): pass
rect(ox, oy, 45.6, 3.0, 12.0, 6.6, 1.4, "none", passes=1)
line(tx, ty+2.2*S, tx+12*S, ty+2.2*S, 1.1); line(tx, ty+4.4*S, tx+12*S, ty+4.4*S, 1.1)
line(tx+2.4*S, ty, tx+2.4*S, ty+6.6*S, 1.1)
for i, (a, b) in enumerate((("BS", "Interface"), ("1", "3-line SPI"), ("0", "4-line SPI"))):
    text(tx+1.2*S, ty+(1.6+i*2.2)*S, a, 14, TYPE, "middle"); text(tx+7.2*S, ty+(1.6+i*2.2)*S, b, 14, TYPE, "middle")
text(ox+61.8*S, oy+3.5*S, "2.13inch e-Paper HAT", 15, TYPE, "start", rot=90)
circ(ox+4.4*S, oy+26.6*S, 26, 2.0, PAPER); text(ox+4.4*S, oy+27.6*S, "V4", 20, TYPE, "middle", rot=-20)
# 2x20 GPIO header (unused)
rect(ox, oy, 7.6, 24.5, 51.0, 5.2, 2.0, "#cfc8b8", r=0.2)
for i in range(20):
    for r_ in (0, 1): rect(ox, oy, 8.5 + i*2.54, 25.2 + r_*2.4, 0.9, 0.9, 1, INK, passes=1)
o('</g>')

# ---- back wiring
o('<g filter="url(#ink)">')
def P(x, y): return ox+x*S, oy+y*S
PX = 82.39
names = ["VCC", "GND", "DIN", "CLK", "CS", "DC", "RST", "BUSY"]
target = {"VCC": 16, "GND": 3, "DIN": 5, "CLK": 4, "CS": 1, "DC": 2, "RST": 6, "BUSY": 7}   # from firmware/epd.py
for i, nm in enumerate(names):
    sx, sy = P(24.5 + i*2.36, 7.5)
    k = target[nm]
    ex, ey = P(PX, pin_y(k))
    col = RED if nm == "VCC" else INK
    if nm == "VCC":
        d = f"M{sx:.1f},{sy:.1f} C{sx-30:.1f},{sy+230:.1f} {ox+70*S:.1f},{ey-10:.1f} {ex:.1f},{ey:.1f}"
    else:
        c1y = sy + 50 + i*16
        d = f"M{sx:.1f},{sy:.1f} C{sx+4:.1f},{c1y:.1f} {ox+(66-i*0.6)*S:.1f},{ey+6:.1f} {ex:.1f},{ey:.1f}"
    o(f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="8" stroke-linecap="round"/>')
    o(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.8" stroke-linecap="round"/>')
    blob(sx, sy, 5, col); blob(ex, ey, 6, col)
# buttons on the back (legs through the perfboard)
legs = {"A": (61.2 - 12, 84 - 22.8 - 12), "B": (84 - 37.0 - 12, 0)}
btnA_x, btnB_x = 84 - 22.8 - 12, 84 - 37.0 - 12      # left edges seen from the back
for bx_, lab in ((btnA_x, "A"), (btnB_x, "B")):
    rect(ox, oy, bx_, 32.5, 12, 12, 1.4, "none", r=0.5, dash="9 6", passes=1)
    text(ox+(bx_+6)*S, oy+40*S, f"btn {lab}", 22, HAND, "middle")
    for (lx, ly) in ((bx_+0.6, 33.7), (bx_+11.4, 33.7), (bx_+0.6, 43.3), (bx_+11.4, 43.3)):
        blob(*P(lx, ly), 5)
# ground bus
gy = 47.4
line(*P(32.0, gy), *P(80.4, gy), 3.2)
gx_end, gy_end = P(PX, pin_y(18))
o(f'<path d="M{ox+80.4*S:.1f},{oy+gy*S:.1f} Q{gx_end-6:.1f},{oy+gy*S:.1f} {gx_end:.1f},{gy_end:.1f}" fill="none" stroke="{INK}" stroke-width="3.2"/>')
blob(gx_end, gy_end, 6)
for bx_ in (btnA_x, btnB_x):
    line(*P(bx_+0.6, 43.3), *P(bx_+0.6, gy), 2.4); blob(*P(bx_+0.6, gy), 5)
# button signal wires
for bx_, k in ((btnA_x, 11), (btnB_x, 12)):
    sx, sy = P(bx_+11.4, 33.7); ex, ey = P(PX, pin_y(k))
    d = f"M{sx:.1f},{sy:.1f} C{sx+10:.1f},{sy-70:.1f} {ex-140:.1f},{ey:.1f} {ex:.1f},{ey:.1f}"
    o(f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="8"/>')
    o(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2.8"/>'); blob(ex, ey, 6)
# charger pins come through the board here (6 pins, front-side header)
for i in range(6): circ(*P(33.4, 34 + i*2.54), 6.5, 1.8, PAPER)
o_minus, o_plus = P(33.4, 34.0), P(33.4, 46.7)
bminus, bplus = P(33.4, 36.54), P(33.4, 39.08)
blob(*o_minus, 5); blob(*o_plus, 5, RED)
line(o_minus[0], o_minus[1], o_minus[0]+18, o_minus[1]+10, 2.4); line(o_minus[0]+18, o_minus[1]+10, o_minus[0]+18, oy+gy*S, 2.4)
# OUT+ -> VSYS (red)
vx, vy = P(PX, pin_y(19))
d = f"M{o_plus[0]:.1f},{o_plus[1]:.1f} L{o_plus[0]+12:.1f},{oy+49.6*S:.1f} L{ox+79.6*S:.1f},{oy+49.6*S:.1f} Q{vx-4:.1f},{oy+49.6*S:.1f} {vx:.1f},{vy:.1f}"
o(f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="3.4" stroke-linejoin="round"/>'); blob(vx, vy, 6, RED)
# battery leads -> B+ / B-
for (pt, col, yy) in ((bplus, RED, 40.2), (bminus, INK, 37.4)):
    d = f"M{ox+30.8*S:.1f},{oy+yy*S:.1f} Q{ox+32.2*S:.1f},{oy+yy*S:.1f} {pt[0]:.1f},{pt[1]:.1f}"
    o(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3"/>'); blob(*pt, 5, col)
o('</g>')

# ---- back labels
o('<g filter="url(#inkText)">')
pinnames = ["GP16", "GP17", "GND", "GP18", "GP19", "GP20", "GP21", "GND", "GP22", "RUN",
            "GP26", "GP27", "AGND", "GP28", "VREF", "3V3", "3V3_EN", "GND", "VSYS", "VBUS"]
phys = list(range(21, 41))
used = {1: "CS", 2: "DC", 3: "e-paper GND", 4: "CLK", 5: "DIN", 6: "RST", 7: "BUSY",
        11: "button A (prev)", 12: "button B (next)", 16: "e-paper VCC", 18: "ground bus", 19: "charger OUT+"}
for k in range(1, 21):
    x, y = ox+86.2*S, oy+pin_y(k)*S + 6
    u = k in used
    col = RED if k in (16, 19) else INK
    text(x, y, f"{phys[k-1]:>2} {pinnames[k-1]}", 17 if u else 15, TYPE, "start", weight="bold" if u else "normal",
         fill=col if u else "#6d665b")
    if u: text(x + 118, y, "&#8592; " + used[k], 17, HAND, "start", fill=col)
for i, nm in enumerate(names):
    x, y = P(24.5 + i*2.36, 0.2)
    text(x, y - 6, nm, 15, TYPE, "start", rot=-62, fill=RED if nm == "VCC" else INK)
callout(*P(10, 12), ox-60, oy-62, ["e-paper driver board (Waveshare HAT)"], "start", 21)
callout(*P(51.6, 7.8), ox+60*S, oy-62, ["BS switch = 0 &#8594; 4-wire SPI"], "start", 21)
callout(*P(12, 50.6), ox+0*S, oy+57.5*S, ["battery sits behind the charger"], "start", 21)
callout(*P(56, gy), ox+50*S, oy+57.5*S, ["ground bus"], "start", 21)
callout(*P(33.4, 34.0), ox+24*S, oy+65*S, ["charger pins: OUT&#8722; &#183; B&#8722; &#183; B+ &#183; &#8230; &#183; OUT+"], "end", 21)
text(ox+26*S, oy+36.6*S, "B&#8722;", 15, TYPE, "start"); text(ox+26.6*S, oy+39.7*S, "B+", 15, TYPE, "start", fill=RED)
o('</g>')

# ================================================================ table
o('<g filter="url(#inkText)">')
ty0 = 1300
line(110, ty0 - 34, W - 110, ty0 - 36, 2)
text(110, ty0 + 8, "What goes where", 38, HAND, weight="bold")
cols = [
  ("e-paper (HAT pin &#8594; Pico)", [("VCC", "3V3 OUT", "pin 36", True), ("GND", "GND", "pin 23", False),
     ("DIN", "GP19", "pin 25", False), ("CLK", "GP18", "pin 24", False), ("CS", "GP16", "pin 21", False),
     ("DC", "GP17", "pin 22", False), ("RST", "GP20", "pin 26", False), ("BUSY", "GP21", "pin 27", False)]),
  ("buttons", [("A &#183; prev", "GP26", "pin 31", False), ("B &#183; next", "GP27", "pin 32", False),
     ("other leg", "GND bus", "pin 38", False), ("pull-ups", "internal", "", False), ("40-pin header", "not used", "", False)]),
  ("power", [("LiPo +", "TP4056 B+", "", True), ("LiPo &#8722;", "TP4056 B&#8722;", "", False),
     ("TP4056 OUT+", "VSYS", "pin 39", True), ("TP4056 OUT&#8722;", "GND", "pin 38", False),
     ("battery level", "GP29 / ADC3", "VSYS&#247;3, inside Pico", False)]),
]
xs = [110, 960, 1700]
for (title, rows), x0 in zip(cols, xs):
    text(x0, ty0 + 62, title, 27, HAND, weight="bold")
    for i, (a, b, c_, red) in enumerate(rows):
        y = ty0 + 104 + i*36
        col = RED if red else INK
        text(x0, y, a, 22, TYPE, fill=col); text(x0 + 220, y, "&#8594; " + b, 22, TYPE, fill=col)
        if c_: text(x0 + 470, y, c_, 20, HAND, fill="#4a443b")
text(W - 110, H - 40, "red ink = power &#183; pin numbers are the Pico&#8217;s physical pins", 22, HAND, "end", fill="#4a443b")
o('</g>')
o('</svg>')
open(__import__("pathlib").Path(__file__).resolve().parent.parent / "docs" / "wiring.svg", "w").write("\n".join(out))
print("ok")
