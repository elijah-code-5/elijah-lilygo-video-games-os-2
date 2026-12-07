name=Elijah LilyGO OS
This is a MicroPython OS-style launcher for LilyGO touch displays.

## Included
- Touch-style home screen
- Apps launcher
- Clock app
- Notes app
- Video player for MJPEG AVI or extracted frame folders
- Two original games

## Important
This is not a desktop operating system or an Android OS. Standard MicroPython does not provide AVI/Xvid/MP4 decoding. The included player is prepared for **MJPEG AVI with no audio** only where the installed firmware provides a compatible decoder.

## Board setup
1. Install MicroPython on your exact LilyGO board.
2. Copy the project files to the board.
3. Copy videos to `/sd/videos` in MJPEG AVI format.
4. Adjust `board.py` for the exact display, touch controller, SPI, and SD-card pins.
