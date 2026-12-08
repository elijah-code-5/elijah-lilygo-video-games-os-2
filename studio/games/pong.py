import time, hal

def run():
    px, PW = 100, 50; bx, by = 120, 100; vx, vy = 3, 4; sc = 0
    hal.clear()
    while True:
        t = hal.touch_xy()
        hal.rect(px, 300, PW, 6, hal.BLACK)
        if t: px = max(0, min(hal.W - PW, t[0] - PW // 2))
        hal.rect(px, 300, PW, 6, hal.WHITE)
        hal.rect(bx, by, 6, 6, hal.BLACK)
        bx += vx; by += vy
        if bx <= 0 or bx >= hal.W - 6: vx = -vx
        if by <= 0: vy = -vy
        if by >= 294 and px - 6 <= bx <= px + PW: vy = -abs(vy); sc += 1
        if by > hal.H: break
        hal.rect(bx, by, 6, 6, hal.WHITE)
        time.sleep_ms(20)
    hal.text("GAME OVER  %d" % sc, 50, 150); time.sleep(2)
