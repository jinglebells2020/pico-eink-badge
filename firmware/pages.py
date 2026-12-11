# Edit this file to change what the badge shows.
# Each page: a title (white text on a black bar) and lines of (text, size).
# Size 1 = 8 px tall, 2 = 16 px, ... The screen is 250 px wide, so size 4 fits ~7 chars.

PAGES = [
    {"title": "HELLO my name is", "lines": [("ALEX", 5)]},
    {"title": "ALEX EXAMPLE", "lines": [("hardware", 2), ("tinkerer", 2)]},
    {"title": "FIND ME", "lines": [("@yourhandle", 2), ("you@example.com", 1)]},
    # QR page: the code comes from qr_data.py (make your own with tools/make_qr.py)
    {"qr": "link", "lines": [("scan me", 2), ("source code", 1)]},
]

# 90 or 270. Flip this if the picture shows up upside down.
ROTATE = 270
