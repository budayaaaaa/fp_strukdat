import math
import os
import tkinter as tk
from tkinter import ttk, messagebox

from PIL import Image, ImageTk

from backend import MapGraph, solve_in_order, solve_greedy

HERE = os.path.dirname(os.path.abspath(__file__))
MAP_FILE = os.path.join(HERE, "map.png")
MAX_SIZE = 780              
WORLD_W_M = 2000.0          
HIT_RADIUS = 14             
MAP_PX = 1080               

POIS_PX = {
    "Anarchy Acres": (560, 250),
    "Pleasant Park": (305, 305),
    "Loot Lake":     (470, 395),
    "Wailing Woods": (880, 320),
    "Tomato Town":   (715, 340),
    "Lonely Lodge":  (945, 430),
    "Dusty Depot":   (628, 485),
    "Retail Row":    (800, 575),
    "Greasy Grove":  (247, 665),
    "Salty Springs": (615, 655),
    "Fatal Fields":  (640, 810),
    "Moisty Mire":   (880, 830),
    "Flush Factory": (380, 925),
}

ROADS = [
    ("Pleasant Park", "Anarchy Acres"), ("Pleasant Park", "Loot Lake"),
    ("Pleasant Park", "Greasy Grove"), ("Anarchy Acres", "Tomato Town"),
    ("Loot Lake", "Dusty Depot"), ("Tomato Town", "Wailing Woods"),
    ("Tomato Town", "Dusty Depot"), ("Wailing Woods", "Lonely Lodge"),
    ("Lonely Lodge", "Retail Row"), ("Dusty Depot", "Retail Row"),
    ("Dusty Depot", "Salty Springs"), ("Salty Springs", "Fatal Fields"),
    ("Fatal Fields", "Flush Factory"), ("Fatal Fields", "Moisty Mire"),
    ("Retail Row", "Moisty Mire"), ("Greasy Grove", "Flush Factory"),
]

ROUTE_COLORS = ["#ff3b30", "#ff9500", "#ffcc00", "#34c759", "#00c7be",
                "#007aff", "#af52de", "#ff2d92"]


class NavApp:
    def __init__(self, root):
        self.root = root
        root.title("Navigasi Multi Tujuan - Peta Fortnite")

        self.graph = MapGraph(WORLD_W_M, WORLD_W_M)
        self.start = None
        self.dests = []         
        self.result = None
        self.mode = tk.StringVar(value="order")
        self.anim_id = None
        self.anim_pts = []
        self.anim_item = None

        self._build_ui()
        self.load_map(MAP_FILE)
        self.build_graph()
        self.redraw()

    def _build_ui(self):
        self.canvas = tk.Canvas(self.root, width=MAX_SIZE, height=MAX_SIZE, bg="black",
                                highlightthickness=0)
        self.canvas.grid(row=0, column=0, rowspan=2)
        self.canvas.bind("<Button-1>", self.on_left)

        side = ttk.Frame(self.root, padding=8)
        side.grid(row=0, column=1, sticky="n")

        ttk.Label(side, text="Mode rute", font=("", 11, "bold")).pack(anchor="w")
        ttk.Radiobutton(side, text="Sesuai Urutan", variable=self.mode,
                        value="order").pack(anchor="w")
        ttk.Radiobutton(side, text="Otomatis (Greedy)", variable=self.mode,
                        value="greedy").pack(anchor="w")

        ttk.Button(side, text="Hitung Rute", command=self.compute).pack(fill="x", pady=(8, 2))
        ttk.Button(side, text="Reset Pilihan", command=self.reset_selection).pack(fill="x", pady=2)

        self.info = tk.Text(side, width=36, height=30, wrap="word", state="disabled",
                            font=("Menlo", 10))
        self.info.pack(pady=(8, 0))
        self.set_info("Klik POI pertama sebagai titik awal,\nlalu klik beberapa POI tujuan.\n\nAngka pada jalan = jarak (meter).")

    def set_info(self, text):
        self.info.configure(state="normal")
        self.info.delete("1.0", "end")
        self.info.insert("end", text)
        self.info.configure(state="disabled")

    def load_map(self, path):
        img = Image.open(path).convert("RGB")
        scale = min(MAX_SIZE / img.width, MAX_SIZE / img.height, 1.0)
        size = (int(img.width * scale), int(img.height * scale))
        self.map_img = ImageTk.PhotoImage(img.resize(size, Image.LANCZOS))
        self.cw, self.ch = size
        self.canvas.configure(width=self.cw, height=self.ch)
        self.graph.world_w = WORLD_W_M
        self.graph.world_h = WORLD_W_M * img.height / img.width

    def build_graph(self):
        """Node dan jalan dibuat SEKALI dari data tetap di atas."""
        for name, (x, y) in POIS_PX.items():
            self.graph.add_node(name, x / MAP_PX, y / MAP_PX)
        for a, b in ROADS:
            self.graph.add_road(a, b)

    def px(self, name):
        x, y = self.graph.nodes[name]
        return x * self.cw, y * self.ch

    def poi_at(self, ex, ey):
        best, bd = None, HIT_RADIUS
        for n in self.graph.nodes:
            x, y = self.px(n)
            d = math.hypot(x - ex, y - ey)
            if d <= bd:
                best, bd = n, d
        return best

    def on_left(self, e):
        hit = self.poi_at(e.x, e.y)
        if not hit:
            return
        self.stop_anim()
        self.result = None
        if self.start is None:
            self.start = hit
        elif hit == self.start:
            return
        elif hit in self.dests:
            self.dests.remove(hit)
        else:
            self.dests.append(hit)
        self.redraw()

    def reset_selection(self):
        self.stop_anim()
        self.start, self.dests, self.result = None, [], None
        self.redraw()
        self.set_info("Klik POI pertama sebagai titik awal,\nlalu klik beberapa POI tujuan.\n\nAngka pada jalan = jarak (meter).")

    def compute(self):
        if self.start is None or not self.dests:
            messagebox.showwarning("Belum lengkap", "Pilih 1 titik awal dan minimal 1 tujuan.")
            return
        solver = solve_in_order if self.mode.get() == "order" else solve_greedy
        other = solve_greedy if self.mode.get() == "order" else solve_in_order
        self.result = solver(self.graph, self.start, self.dests)
        alt = other(self.graph, self.start, self.dests)

        lines = ["Mode: " + ("Sesuai Urutan" if self.mode.get() == "order"
                             else "Otomatis (Greedy)"), ""]
        lines.append("Urutan kunjungan:")
        lines.append("  " + " -> ".join(self.result["order"]))
        lines.append("")
        lines.append("Jarak tiap ruas:")
        for i, leg in enumerate(self.result["legs"], 1):
            lines.append(f"{i}. {leg['from']} -> {leg['to']}: {leg['dist']:.0f} m")
            if len(leg["path"]) > 2:
                lines.append("   via " + ", ".join(leg["path"][1:-1]))
        lines.append("")
        lines.append(f"TOTAL: {self.result['total']:.0f} m")
        lines.append("")
        lbl = "Greedy" if self.mode.get() == "order" else "Sesuai Urutan"
        lines.append(f"(Pembanding {lbl}: {alt['total']:.0f} m)")
        self.set_info("\n".join(lines))
        self.redraw()
        self.start_anim()

    def label(self, x, y, text, fill="white"):
        self.canvas.create_text(x + 1, y + 1, text=text, fill="black", font=("", 10, "bold"))
        self.canvas.create_text(x, y, text=text, fill=fill, font=("", 10, "bold"))

    def redraw(self):
        c = self.canvas
        c.delete("all")
        c.create_image(0, 0, image=self.map_img, anchor="nw")

        drawn, road_labels = set(), []
        for a, nbs in self.graph.adj.items():
            for b, w in nbs.items():
                if (b, a) in drawn:
                    continue
                drawn.add((a, b))
                (x1, y1), (x2, y2) = self.px(a), self.px(b)
                c.create_line(x1, y1, x2, y2, fill="#f5f5f5", width=2, dash=(5, 4))
                road_labels.append(((x1 + x2) / 2, (y1 + y2) / 2, f"{w:.0f}"))
        for mx, my, txt in road_labels:
            c.create_rectangle(mx - 14, my - 8, mx + 14, my + 8, fill="white", outline="#555")
            c.create_text(mx, my, text=txt, fill="black", font=("", 8, "bold"))

        self.anim_pts = []
        if self.result:
            for i, leg in enumerate(self.result["legs"]):
                col = ROUTE_COLORS[i % len(ROUTE_COLORS)]
                pts = [self.px(n) for n in leg["path"]]
                flat = [v for p in pts for v in p]
                c.create_line(*flat, fill=col, width=5, arrow="last", arrowshape=(12, 14, 5),
                              joinstyle="round")
                mx, my = (pts[-2][0] + pts[-1][0]) / 2, (pts[-2][1] + pts[-1][1]) / 2
                self.label(mx, my - 12, f"{leg['dist']:.0f} m", col)
                self.anim_pts.extend(pts if not self.anim_pts else pts[1:])

        order_no = {}
        if self.result:
            for i, n in enumerate(self.result["order"][1:], 1):
                order_no[n] = i
        else:
            for i, n in enumerate(self.dests, 1):
                order_no[n] = i
        for n in self.graph.nodes:
            x, y = self.px(n)
            if n == self.start:
                fill, txt, r = "#2ecc71", "S", 11
            elif n in order_no:
                fill, txt, r = "#3498db", str(order_no[n]), 11
            else:
                fill, txt, r = "white", "", 6
            c.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline="black", width=2)
            if txt:
                c.create_text(x, y, text=txt, fill="white", font=("", 10, "bold"))
                self.label(x, y + r + 10, n)

    def start_anim(self):
        self.stop_anim()
        if len(self.anim_pts) < 2:
            return
        dense = []
        for (x1, y1), (x2, y2) in zip(self.anim_pts, self.anim_pts[1:]):
            n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 4))
            for k in range(n):
                dense.append((x1 + (x2 - x1) * k / n, y1 + (y2 - y1) * k / n))
        dense.append(self.anim_pts[-1])
        self.dense = dense
        self.anim_i = 0
        x, y = dense[0]
        self.anim_item = self.canvas.create_oval(x - 7, y - 7, x + 7, y + 7,
                                                 fill="yellow", outline="black", width=2)
        self.step_anim()

    def step_anim(self):
        if self.anim_i >= len(self.dense):
            return
        x, y = self.dense[self.anim_i]
        self.canvas.coords(self.anim_item, x - 7, y - 7, x + 7, y + 7)
        self.anim_i += 1
        self.anim_id = self.root.after(16, self.step_anim)

    def stop_anim(self):
        if self.anim_id:
            self.root.after_cancel(self.anim_id)
            self.anim_id = None


if __name__ == "__main__":
    root = tk.Tk()
    if not os.path.exists(MAP_FILE):
        messagebox.showerror("map.png tidak ada",
                             f"Taruh gambar peta bernama map.png di:\n{HERE}")
        raise SystemExit
    NavApp(root)
    root.mainloop()