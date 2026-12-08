import os, sys, subprocess, threading, shutil, glob

FROZEN = getattr(sys, "frozen", False)
# Child-process entry points so the bundled esptool/mpremote work inside the AppImage
if len(sys.argv) > 1 and sys.argv[1] in ("--esptool", "--mpremote"):
    tool = sys.argv[1]; sys.argv = [tool[2:]] + sys.argv[2:]
    if tool == "--esptool":
        import esptool; esptool._main() if hasattr(esptool, "_main") else esptool.main()
    else:
        from mpremote.main import main; main()
    sys.exit(0)

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import serial.tools.list_ports as lp

HERE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(HERE, "bin", "ffmpeg")
if not os.path.exists(FFMPEG):
    FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
GAMES = os.path.join(HERE, "games")
SELF = [sys.executable] + ([] if FROZEN else [os.path.abspath(__file__)])

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("T-HMI Studio"); self.geometry("720x560")
        top = ttk.Frame(self); top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="Device port:").pack(side="left")
        self.port = tk.StringVar()
        self.cb = ttk.Combobox(top, textvariable=self.port, width=24); self.cb.pack(side="left", padx=4)
        ttk.Button(top, text="Refresh", command=self.refresh).pack(side="left")
        nb = ttk.Notebook(self); nb.pack(fill="both", expand=True, padx=8)
        self.flash_tab(nb); self.install_tab(nb); self.convert_tab(nb); self.games_tab(nb)
        self.log = tk.Text(self, height=10, bg="#111", fg="#ddd"); self.log.pack(fill="x", padx=8, pady=6)
        self.refresh()

    def refresh(self):
        ports = [p.device for p in lp.comports()]
        self.cb["values"] = ports
        if ports and not self.port.get(): self.port.set(ports[0])

    def say(self, s):
        self.log.insert("end", s); self.log.see("end")

    def run(self, cmd, done=None):
        def work():
            try:
                p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                for line in p.stdout: self.after(0, self.say, line)
                p.wait(); self.after(0, self.say, f"-- exit {p.returncode}\n")
            except Exception as e:
                self.after(0, self.say, f"ERROR: {e}\n")
            if done: self.after(0, done)
        threading.Thread(target=work, daemon=True).start()

    def need_port(self):
        if not self.port.get(): messagebox.showerror("No port", "Plug in the T-HMI and press Refresh."); return False
        return True

    # ---- Flash MicroPython firmware
    def flash_tab(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="1. Flash firmware")
        self.fw = tk.StringVar(); self.erase = tk.BooleanVar(value=True)
        ttk.Label(f, text="MicroPython .bin for ESP32-S3 (flashed at 0x0):").pack(anchor="w", padx=8, pady=(10,0))
        r = ttk.Frame(f); r.pack(fill="x", padx=8)
        ttk.Entry(r, textvariable=self.fw).pack(side="left", fill="x", expand=True)
        ttk.Button(r, text="Browse", command=lambda: self.fw.set(filedialog.askopenfilename(filetypes=[("bin","*.bin")]) or self.fw.get())).pack(side="left")
        ttk.Checkbutton(f, text="Erase flash first", variable=self.erase).pack(anchor="w", padx=8, pady=6)
        ttk.Label(f, text="If the board is not detected, hold BOOT while plugging in USB.").pack(anchor="w", padx=8)
        ttk.Button(f, text="Flash", command=self.do_flash).pack(anchor="w", padx=8, pady=8)

    def do_flash(self):
        if not self.need_port() or not os.path.isfile(self.fw.get()): return messagebox.showerror("Firmware", "Choose a .bin file.")
        base = SELF + ["--esptool", "--chip", "esp32s3", "--port", self.port.get()]
        def write(): self.run(base + ["--baud", "460800", "write_flash", "-z", "0x0", self.fw.get()])
        if self.erase.get(): self.run(base + ["erase_flash"], done=write)
        else: write()

    # ---- Install OS files
    def install_tab(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="2. Install OS")
        self.osdir = tk.StringVar()
        ttk.Label(f, text="Folder with your OS files (main.py, boot.py, ...):").pack(anchor="w", padx=8, pady=(10,0))
        r = ttk.Frame(f); r.pack(fill="x", padx=8)
        ttk.Entry(r, textvariable=self.osdir).pack(side="left", fill="x", expand=True)
        ttk.Button(r, text="Browse", command=lambda: self.osdir.set(filedialog.askdirectory() or self.osdir.get())).pack(side="left")
        ttk.Button(f, text="Copy to device and reset", command=self.do_install).pack(anchor="w", padx=8, pady=10)

    def do_install(self):
        if not self.need_port() or not os.path.isdir(self.osdir.get()): return messagebox.showerror("OS folder", "Choose your OS folder.")
        d = self.osdir.get().rstrip("/") + "/."
        self.run(SELF + ["--mpremote", "connect", self.port.get(), "fs", "cp", "-r", d, ":", "+", "reset"])

    # ---- MP4 -> AVI converter
    def convert_tab(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="3. Video converter")
        self.files = []; self.fps = tk.StringVar(value="15"); self.q = tk.StringVar(value="7")
        self.audio = tk.BooleanVar(value=True); self.land = tk.BooleanVar(value=True)
        ttk.Button(f, text="Choose MP4 files...", command=self.pick_videos).pack(anchor="w", padx=8, pady=8)
        self.vl = ttk.Label(f, text="No files chosen"); self.vl.pack(anchor="w", padx=8)
        o = ttk.Frame(f); o.pack(anchor="w", padx=8, pady=8)
        ttk.Label(o, text="FPS").grid(row=0, column=0); ttk.Entry(o, textvariable=self.fps, width=5).grid(row=0, column=1, padx=4)
        ttk.Label(o, text="JPEG quality (2 best - 15 smallest)").grid(row=0, column=2); ttk.Entry(o, textvariable=self.q, width=5).grid(row=0, column=3, padx=4)
        ttk.Checkbutton(f, text="Landscape 320x240 (off = portrait 240x320)", variable=self.land).pack(anchor="w", padx=8)
        ttk.Checkbutton(f, text="Include audio (PCM 22050 Hz mono)", variable=self.audio).pack(anchor="w", padx=8)
        ttk.Button(f, text="Convert", command=self.do_convert).pack(anchor="w", padx=8, pady=8)
        ttk.Button(f, text="Upload converted AVIs to device /videos", command=self.upload_avi).pack(anchor="w", padx=8)

    def pick_videos(self):
        self.files = list(filedialog.askopenfilenames(filetypes=[("Video", "*.mp4 *.mkv *.mov *.webm")]))
        self.vl["text"] = f"{len(self.files)} file(s) chosen"

    def do_convert(self):
        w, h = (320, 240) if self.land.get() else (240, 320)
        vf = f"fps={self.fps.get()},scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2"
        for src in self.files:
            out = os.path.splitext(src)[0] + "_thmi.avi"
            cmd = [FFMPEG, "-y", "-i", src, "-vf", vf, "-c:v", "mjpeg", "-q:v", self.q.get(), "-pix_fmt", "yuvj420p"]
            cmd += ["-c:a", "pcm_s16le", "-ar", "22050", "-ac", "1"] if self.audio.get() else ["-an"]
            self.run(cmd + [out])

    def upload_avi(self):
        if not self.need_port(): return
        avis = [os.path.splitext(s)[0] + "_thmi.avi" for s in self.files]
        avis = [a for a in avis if os.path.exists(a)]
        if not avis: return messagebox.showerror("Upload", "Convert some videos first.")
        cmd = SELF + ["--mpremote", "connect", self.port.get(), "fs", "mkdir", ":videos", "+"]
        for a in avis: cmd += ["fs", "cp", a, ":videos/" + os.path.basename(a), "+"]
        self.run(cmd[:-1])

    # ---- Games
    def games_tab(self, nb):
        f = ttk.Frame(nb); nb.add(f, text="4. Games")
        self.gv = {}
        ttk.Label(f, text="Bundled games (hal.py is always installed with them):").pack(anchor="w", padx=8, pady=8)
        for p in sorted(glob.glob(os.path.join(GAMES, "*.py"))):
            n = os.path.basename(p)
            if n == "hal.py": continue
            self.gv[p] = tk.BooleanVar(value=True)
            ttk.Checkbutton(f, text=n[:-3], variable=self.gv[p]).pack(anchor="w", padx=20)
        ttk.Button(f, text="Install selected games", command=self.do_games).pack(anchor="w", padx=8, pady=10)

    def do_games(self):
        if not self.need_port(): return
        sel = [p for p, v in self.gv.items() if v.get()] + [os.path.join(GAMES, "hal.py")]
        cmd = SELF + ["--mpremote", "connect", self.port.get(), "fs", "mkdir", ":games", "+"]
        for p in sel: cmd += ["fs", "cp", p, ":games/" + os.path.basename(p), "+"]
        self.run(cmd[:-1])

if __name__ == "__main__":
    App().mainloop()
