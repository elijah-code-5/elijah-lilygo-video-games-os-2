import time, random, hal
C = 12; GW = hal.W // C; GH = hal.H // C

def run():
    s = [(GW // 2, GH // 2)]; d = (1, 0); sc = 0
    f = (random.randrange(GW), random.randrange(GH))
    hal.clear(); hal.rect(f[0]*C, f[1]*C, C-1, C-1, hal.RED)
    while True:
        t = hal.touch_xy()
        if t:  # touch left half = turn left, right half = turn right
            d = (d[1], -d[0]) if t[0] < hal.W // 2 else (-d[1], d[0])
            time.sleep_ms(150)
        h = (s[0][0] + d[0], s[0][1] + d[1])
        if h in s or not (0 <= h[0] < GW and 0 <= h[1] < GH): break
        s.insert(0, h); hal.rect(h[0]*C, h[1]*C, C-1, C-1, hal.GREEN)
        if h == f:
            sc += 1; f = (random.randrange(GW), random.randrange(GH))
            hal.rect(f[0]*C, f[1]*C, C-1, C-1, hal.RED)
        else:
            x, y = s.pop(); hal.rect(x*C, y*C, C, C, hal.BLACK)
        time.sleep_ms(120)
    hal.text("GAME OVER  %d" % sc, 50, 150); time.sleep(2)
