# Waveshare 2.13" e-Paper, 122x250 pixels. Supports panel "v2" and "v4".
# You draw on a landscape 250x122 canvas; show() rotates it for the panel.
import framebuf
import micropython
from machine import Pin, SPI
from time import sleep_ms, ticks_ms, ticks_diff

W, H = 250, 122              # landscape canvas
NATIVE_W, NATIVE_H = 122, 250
NATIVE_STRIDE = 16           # 122 px -> 16 bytes per panel row

# V2 has no waveform in OTP, so the full-refresh LUT is sent on every init
# (from Waveshare's epd2in13_V2 driver).
LUT_V2_FULL = bytes([
    0x80, 0x60, 0x40, 0x00, 0x00, 0x00, 0x00,
    0x10, 0x60, 0x20, 0x00, 0x00, 0x00, 0x00,
    0x80, 0x60, 0x40, 0x00, 0x00, 0x00, 0x00,
    0x10, 0x60, 0x20, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
    0x03, 0x03, 0x00, 0x00, 0x02,
    0x09, 0x09, 0x00, 0x00, 0x02,
    0x03, 0x03, 0x00, 0x00, 0x02,
    0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00,
])
V2_GATE_V = 0x15
V2_SOURCE_V = (0x41, 0xA8, 0x32)
V2_DUMMY_LINE = 0x30
V2_GATE_TIME = 0x0A


@micropython.viper
def _rotate(src: ptr8, dst: ptr8, rot: int):
    # src: landscape MONO_HLSB 250x122, 32 bytes/row, 1 = ink
    # dst: panel buffer 16 bytes/row x 250 rows, 0 = black
    for i in range(4000):
        dst[i] = 0xFF
    for ly in range(122):
        row = ly * 32
        for lx in range(250):
            if src[row + (lx >> 3)] & (0x80 >> (lx & 7)):
                if rot == 90:
                    nx = ly
                    ny = 249 - lx
                else:
                    nx = 121 - ly
                    ny = lx
                idx = ny * 16 + (nx >> 3)
                dst[idx] = dst[idx] & (0xFF ^ (0x80 >> (nx & 7)))


class EPD(framebuf.FrameBuffer):
    def __init__(self, sck=18, mosi=19, cs=16, dc=17, rst=20, busy=21, rotate=90, panel="v4"):
        self.panel_version = panel
        # SPI0 grabs GP16 as MISO by default; the Pin() calls below take it back for CS.
        self.spi = SPI(0, baudrate=4_000_000, sck=Pin(sck), mosi=Pin(mosi))
        self.cs = Pin(cs, Pin.OUT, value=1)
        self.dc = Pin(dc, Pin.OUT, value=0)
        self.rst = Pin(rst, Pin.OUT, value=1)
        self.busy = Pin(busy, Pin.IN)
        self.rotate = rotate
        self.canvas = bytearray(32 * H)
        self.panel = bytearray(NATIVE_STRIDE * NATIVE_H)
        super().__init__(self.canvas, W, H, framebuf.MONO_HLSB)

    def _cmd(self, c, data=None):
        self.dc(0)
        self.cs(0)
        self.spi.write(bytes([c]))
        self.cs(1)
        if data is not None:
            self._data(data)

    def _data(self, d):
        self.dc(1)
        self.cs(0)
        self.spi.write(d if isinstance(d, (bytes, bytearray)) else bytes(d))
        self.cs(1)

    def _wait(self, timeout_ms=10_000):
        t0 = ticks_ms()
        while self.busy.value():
            if ticks_diff(ticks_ms(), t0) > timeout_ms:
                print("epd: BUSY stuck high - check BUSY/RST wiring")
                return False
            sleep_ms(10)
        return True

    def init(self):
        self.rst(1); sleep_ms(20)
        self.rst(0); sleep_ms(2)
        self.rst(1); sleep_ms(20)
        self._wait()
        self._cmd(0x12)                          # software reset
        self._wait()
        if self.panel_version == "v2":
            self._cmd(0x74, [0x54])              # analog block control
            self._cmd(0x7E, [0x3B])              # digital block control
            self._cmd(0x01, [0xF9, 0x00, 0x00])  # 250 gate lines
            self._cmd(0x11, [0x01])              # X+, Y-
            self._cmd(0x44, [0x00, 0x0F])        # RAM X 0..15 (bytes)
            self._cmd(0x45, [0xF9, 0x00, 0x00, 0x00])  # RAM Y 249..0
            self._cmd(0x3C, [0x03])              # border waveform
            self._cmd(0x2C, [0x55])              # VCOM
            self._cmd(0x03, [V2_GATE_V])
            self._cmd(0x04, V2_SOURCE_V)
            self._cmd(0x3A, [V2_DUMMY_LINE])
            self._cmd(0x3B, [V2_GATE_TIME])
            self._cmd(0x32, LUT_V2_FULL)
        else:
            self._cmd(0x01, [0xF9, 0x00, 0x00])  # 250 gate lines
            self._cmd(0x11, [0x03])              # X+, Y+
            self._cmd(0x44, [0x00, 0x0F])        # RAM X 0..15 (bytes)
            self._cmd(0x45, [0x00, 0x00, 0xF9, 0x00])  # RAM Y 0..249
            self._cmd(0x3C, [0x05])              # border waveform
            self._cmd(0x21, [0x00, 0x80])
            self._cmd(0x18, [0x80])              # internal temp sensor
        self._wait()

    def show(self):
        """Wake the panel, push the canvas, full refresh, then deep sleep."""
        _rotate(self.canvas, self.panel, self.rotate)
        self.init()
        self._cmd(0x4E, [0x00])
        self._cmd(0x4F, [0xF9, 0x00] if self.panel_version == "v2" else [0x00, 0x00])
        self._cmd(0x24, self.panel)              # B/W RAM
        # V2 runs the LUT we loaded; V4 loads its waveform from OTP
        self._cmd(0x22, [0xC7] if self.panel_version == "v2" else [0xF7])
        self._cmd(0x20)
        t0 = ticks_ms()
        ok = self._wait()
        self._cmd(0x10, [0x01])                  # deep sleep
        return ok, ticks_diff(ticks_ms(), t0)

    def big_text(self, s, x, y, scale=1, c=1):
        """Built-in 8x8 font, scaled up."""
        if scale == 1:
            self.text(s, x, y, c)
            return
        tmp = framebuf.FrameBuffer(bytearray(len(s) * 8), len(s) * 8, 8, framebuf.MONO_VLSB)
        tmp.text(s, 0, 0, 1)
        for ty in range(8):
            for tx in range(len(s) * 8):
                if tmp.pixel(tx, ty):
                    self.fill_rect(x + tx * scale, y + ty * scale, scale, scale, c)
