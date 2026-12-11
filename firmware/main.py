# E-paper ID badge: Pico + Waveshare 2.13" + 2 buttons.
# GP26 = previous page, GP27 = next page (buttons wired to GND).
from machine import Pin, Timer, ADC
from time import sleep_ms
from epd import EPD, W, H
from pages import PAGES, ROTATE
from qr_data import QR

BTN_PREV, BTN_NEXT = 26, 27


class Buttons:
    """Polled every 10 ms by a timer, so presses during a refresh still count."""

    def __init__(self, pins):
        self.pins = [Pin(p, Pin.IN, Pin.PULL_UP) for p in pins]
        self.state = [1] * len(pins)
        self.stable = [0] * len(pins)
        self.presses = [0] * len(pins)
        self.timer = Timer(period=10, callback=self._tick)

    def _tick(self, _):
        for i, p in enumerate(self.pins):
            v = p.value()
            if v == self.state[i]:
                self.stable[i] = 0
                continue
            self.stable[i] += 1
            if self.stable[i] >= 3:              # 30 ms stable = real change
                self.state[i] = v
                self.stable[i] = 0
                if v == 0:
                    self.presses[i] += 1

    def take(self):
        out = self.presses[:]
        for i in range(len(out)):
            self.presses[i] = 0
        return out


def vsys():
    # Pico: GP29 reads VSYS / 3
    return ADC(29).read_u16() * 3 * 3.3 / 65535


def draw_lines(epd, lines, x0, x1, y0, y1):
    """Stack lines of (text, size), centred in the box x0..x1, y0..y1."""
    gap = 6
    total = sum(8 * s for _, s in lines) + gap * (len(lines) - 1)
    y = y0 + (y1 - y0 - total) // 2
    for text, s in lines:
        epd.big_text(text, x0 + (x1 - x0 - len(text) * 8 * s) // 2, y, s, 1)
        y += 8 * s + gap


def draw_qr(epd, name, x0, y0, m):
    n, rows = QR[name]
    for y, row in enumerate(rows):
        for x in range(n):
            if (row >> (n - 1 - x)) & 1:
                epd.fill_rect(x0 + x * m, y0 + y * m, m, m, 1)
    return n * m


def draw(epd, idx):
    page = PAGES[idx]
    epd.fill(0)
    dots_x = 6

    if "qr" in page:
        # QR on the left, text in the column to its right
        m = max(1, min(4, (H - 4) // QR[page["qr"]][0]))   # biggest that fits
        size = QR[page["qr"]][0] * m
        draw_qr(epd, page["qr"], 8, (H - size) // 2, m)
        col = 8 + size + 6
        draw_lines(epd, page["lines"], col, W, 0, H - 12)
        dots_x = col          # keep the QR's white border clear
    else:
        # black title bar
        epd.fill_rect(0, 0, W, 24, 1)
        t = page["title"]
        s = 2 if len(t) * 16 <= W else 1
        epd.big_text(t, (W - len(t) * 8 * s) // 2, 12 - 4 * s, s, 0)
        draw_lines(epd, page["lines"], 0, W, 24, H - 12)

    # footer: page dots + battery
    for i in range(len(PAGES)):
        x = dots_x + i * 10
        if i == idx:
            epd.fill_rect(x, H - 9, 6, 6, 1)
        else:
            epd.rect(x, H - 9, 6, 6, 1)
    v = "%.2fV" % vsys()
    epd.text(v, W - len(v) * 8 - 4, H - 10, 1)


def load_page():
    try:
        with open("page.txt") as f:
            return int(f.read()) % len(PAGES)
    except Exception:
        return 0


def save_page(i):
    try:
        with open("page.txt", "w") as f:
            f.write(str(i))
    except Exception:
        pass


def main():
    epd = EPD(rotate=ROTATE)
    btn = Buttons([BTN_PREV, BTN_NEXT])
    page = load_page()
    print("badge: start, page", page, "vsys %.2f" % vsys())
    while True:
        draw(epd, page)
        ok, ms = epd.show()
        print("badge: page", page, "refresh", "ok" if ok else "TIMEOUT", ms, "ms")
        while True:
            prev, nxt = btn.take()
            if prev or nxt:
                print("badge: buttons prev=%d next=%d" % (prev, nxt))
                page = (page + nxt - prev) % len(PAGES)
                save_page(page)
                break
            sleep_ms(20)


# Hold the GP26 button while plugging in to skip the badge and stay at the REPL.
# The 2 s pause also leaves time for a Ctrl-C from the computer.
sleep_ms(2000)
if Pin(BTN_PREV, Pin.IN, Pin.PULL_UP).value():
    main()
else:
    print("badge: GP26 held at boot, staying at REPL")
