"""paleo - build five-colour palettes from a base colour and export them."""
import colorsys
import json
import os
import re
import tkinter as tk
from tkinter import ttk, colorchooser, filedialog, simpledialog

SCHEMES = ("complementary", "analogous", "triadic", "shades")
COUNT = 5


def config_dir(name="paleo"):
    """Return (and create) the per-user settings directory for this app."""
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, name)
    os.makedirs(path, exist_ok=True)
    return path


def valid_hex(text):
    return bool(re.fullmatch(r"#[0-9a-fA-F]{6}", text.strip()))


def hex_to_hls(value):
    r, g, b = (int(value[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    return colorsys.rgb_to_hls(r, g, b)


def hls_to_hex(h, l, s):
    l, s = min(max(l, 0.0), 1.0), min(max(s, 0.0), 1.0)
    r, g, b = colorsys.hls_to_rgb(h % 1.0, l, s)
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def generate(base, scheme):
    """Return COUNT hex colours for the scheme; the base is always first."""
    h, l, s = hex_to_hls(base)
    turn = 1 / 360.0
    if scheme == "complementary":
        spec = [(0, l, s), (180, l, s), (0, l * 0.6, s), (180, l * 0.6, s), (0, min(l * 1.4, 0.92), s)]
    elif scheme == "analogous":
        spec = [(0, l, s), (-30, l, s), (30, l, s), (-60, l, s), (60, l, s)]
    elif scheme == "triadic":
        spec = [(0, l, s), (120, l, s), (240, l, s), (120, l * 0.7, s), (240, l * 0.7, s)]
    elif scheme == "shades":
        spec = [(0, l, s)] + [(0, step, s) for step in (0.18, 0.34, 0.72, 0.88)]
    else:
        raise ValueError("unknown scheme: %s" % scheme)
    return [hls_to_hex(h + d * turn, ll, ss) for d, ll, ss in spec]


def apply_locks(fresh, current, locked):
    """Keep locked positions from current; take the rest from fresh."""
    return [current[i] if locked[i] and i < len(current) else fresh[i] for i in range(len(fresh))]


def to_css(colors, prefix="palette"):
    body = "\n".join("  --%s-%d: %s;" % (prefix, i + 1, c.lower()) for i, c in enumerate(colors))
    return ":root {\n%s\n}\n" % body


def to_json(colors, name="palette"):
    return json.dumps({"name": name, "colors": [c.upper() for c in colors]}, indent=2) + "\n"


def to_gpl(colors, name="palette"):
    lines = ["GIMP Palette", "Name: %s" % name, "Columns: %d" % len(colors), "#"]
    for i, c in enumerate(colors):
        r, g, b = (int(c[k:k + 2], 16) for k in (1, 3, 5))
        lines.append("%3d %3d %3d\tcolor-%d %s" % (r, g, b, i + 1, c.upper()))
    return "\n".join(lines) + "\n"


class Paleo:
    def __init__(self, root):
        self.root = root
        root.title("paleo")
        self.store = os.path.join(config_dir(), "palettes.json")
        self.saved = self._load()
        self.colors = generate("#3498DB", "analogous")
        self.locks = [tk.BooleanVar(value=False) for _ in range(COUNT)]
        self.base = tk.StringVar(value="#3498DB")
        self.scheme = tk.StringVar(value="analogous")
        self.status = tk.StringVar(value="Pick a base colour and a scheme.")
        self._build()
        self.redraw()

    def _build(self):
        top = ttk.Frame(self.root, padding=8)
        top.pack(fill="x")
        ttk.Label(top, text="Base").pack(side="left")
        ent = ttk.Entry(top, textvariable=self.base, width=9)
        ent.pack(side="left", padx=4)
        ent.bind("<Return>", lambda e: self.generate())
        ttk.Button(top, text="Pick...", command=self.pick).pack(side="left")
        box = ttk.Combobox(top, textvariable=self.scheme, values=SCHEMES, state="readonly", width=14)
        box.pack(side="left", padx=8)
        box.bind("<<ComboboxSelected>>", lambda e: self.generate())
        ttk.Button(top, text="Generate", command=self.generate).pack(side="left")
        self.row = ttk.Frame(self.root, padding=8)
        self.row.pack(fill="both", expand=True)
        self.tiles, self.labels = [], []
        for i in range(COUNT):
            cell = ttk.Frame(self.row)
            cell.grid(row=0, column=i, sticky="nsew", padx=2)
            self.row.columnconfigure(i, weight=1)
            tile = tk.Label(cell, width=11, height=6, relief="ridge")
            tile.pack(fill="both", expand=True)
            tile.bind("<Button-1>", lambda e, k=i: self.edit(k))
            lab = ttk.Label(cell, text="")
            lab.pack()
            ttk.Checkbutton(cell, text="Lock", variable=self.locks[i]).pack()
            self.tiles.append(tile)
            self.labels.append(lab)
        bot = ttk.Frame(self.root, padding=8)
        bot.pack(fill="x")
        for text, cmd in (("Export CSS", lambda: self.export("css")),
                          ("Export JSON", lambda: self.export("json")),
                          ("Export GPL", lambda: self.export("gpl")),
                          ("Save palette", self.save_palette)):
            ttk.Button(bot, text=text, command=cmd).pack(side="left", padx=2)
        self.saved_box = ttk.Combobox(bot, state="readonly", width=22)
        self.saved_box.pack(side="right")
        self.saved_box.bind("<<ComboboxSelected>>", self.load_saved)
        ttk.Label(bot, text="Saved").pack(side="right", padx=4)
        ttk.Label(self.root, textvariable=self.status, padding=(8, 0, 8, 8)).pack(fill="x")
        self.root.bind("<Control-g>", lambda e: self.generate())
        self.root.bind("<Control-s>", lambda e: self.save_palette())
        self.root.bind("<Control-e>", lambda e: self.export("css"))
        self.refresh_saved()

    def redraw(self):
        for tile, lab, c in zip(self.tiles, self.labels, self.colors):
            tile.config(bg=c)
            lab.config(text=c)

    def generate(self):
        if not valid_hex(self.base.get()):
            self.status.set("Base must look like #RRGGBB.")
            return
        fresh = generate(self.base.get().strip(), self.scheme.get())
        self.colors = apply_locks(fresh, self.colors, [v.get() for v in self.locks])
        self.redraw()
        self.status.set("%s palette from %s." % (self.scheme.get(), self.base.get().upper()))

    def pick(self):
        rgb, _ = colorchooser.askcolor(color=self.base.get(), parent=self.root)
        if rgb:
            self.base.set("#%02X%02X%02X" % tuple(int(v) for v in rgb))
            self.generate()

    def edit(self, i):
        rgb, _ = colorchooser.askcolor(color=self.colors[i], parent=self.root)
        if rgb:
            self.colors[i] = "#%02X%02X%02X" % tuple(int(v) for v in rgb)
            self.locks[i].set(True)
            self.redraw()

    def export(self, kind):
        ext = {"css": ".css", "json": ".json", "gpl": ".gpl"}[kind]
        path = filedialog.asksaveasfilename(defaultextension=ext, initialfile="palette" + ext)
        if not path:
            return
        text = {"css": to_css, "json": to_json, "gpl": to_gpl}[kind](self.colors)
        try:
            with open(path, "w") as fh:
                fh.write(text)
            self.status.set("Wrote %s." % path)
        except OSError as exc:
            self.status.set("Export failed: %s" % exc)

    def _load(self):
        try:
            with open(self.store) as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def refresh_saved(self):
        self.saved_box.config(values=sorted(self.saved))

    def save_palette(self):
        name = simpledialog.askstring("Save palette", "Name:", parent=self.root)
        if name and name.strip():
            self.saved[name.strip()] = list(self.colors)
            try:
                with open(self.store, "w") as fh:
                    json.dump(self.saved, fh, indent=1)
            except OSError:
                self.status.set("Could not write palettes.json.")
                return
            self.refresh_saved()
            self.status.set("Saved '%s'." % name.strip())

    def load_saved(self, _event=None):
        colors = self.saved.get(self.saved_box.get())
        if colors and len(colors) == COUNT and all(valid_hex(c) for c in colors):
            self.colors = list(colors)
            self.redraw()
            self.status.set("Loaded '%s'." % self.saved_box.get())


def main():
    root = tk.Tk()
    Paleo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
