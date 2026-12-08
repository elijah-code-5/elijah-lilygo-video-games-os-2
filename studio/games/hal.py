# Only file to adapt: connect these to your OS's display + touch driver.
W, H = 240, 320
BLACK, WHITE, RED, GREEN = 0x0000, 0xFFFF, 0xF800, 0x07E0   # RGB565

def clear(c=BLACK): rect(0, 0, W, H, c)

def rect(x, y, w, h, c):
    raise NotImplementedError("hal.rect: call your display's fill_rect(x, y, w, h, c)")

def text(s, x, y, c=WHITE):
    raise NotImplementedError("hal.text: call your display's text routine")

def touch_xy():
    """Return (x, y) while the screen is touched, else None."""
    raise NotImplementedError("hal.touch_xy: read your touch controller")
