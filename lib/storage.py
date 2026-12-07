import os
from lib.fs import ensure, exists


def mount_sd():
    ensure("/sd")

    try:
        import sdcard
        import machine
        import vfs

        spi = machine.SPI(2, baudrate=20000000,
                          sck=machine.Pin(12),
                          mosi=machine.Pin(11),
                          miso=machine.Pin(13))
        card = sdcard.SDCard(spi, machine.Pin(10))
        vfs.mount(card, "/sd")
        ensure("/sd/videos")
        return True
    except Exception as exc:
        print("SD card unavailable:", exc)
        return False
