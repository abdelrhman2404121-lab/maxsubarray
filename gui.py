import tkinter as tk
from tkinter import ttk, messagebox
import random

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


BF_CODE = """int maxSubarrayBruteForce(vector<int>& arr) {
    int n = arr.size();
    int maxSum = INT_MIN;

    for (int i = 0; i < n; i++) {
        int currentSum = 0;
        for (int j = i; j < n; j++) {
            currentSum += arr[j];
            bruteForceCounter++;
            maxSum = max(maxSum, currentSum);
        }
    }
    return maxSum;
}"""

DNC_CODE = """int maxCrossingSum(vector<int>& arr, int low, int mid, int high) {
    int sum = 0, leftSum = INT_MIN;
    for (int i = mid; i >= low; i--) {
        sum += arr[i];
        leftSum = max(leftSum, sum);
    }
    sum = 0; int rightSum = INT_MIN;
    for (int i = mid + 1; i <= high; i++) {
        sum += arr[i];
        rightSum = max(rightSum, sum);
    }
    return leftSum + rightSum;
}

int maxSubarrayDivideAndConquer(vector<int>& arr, int low, int high) {
    if (low == high) return arr[low];
    int mid = (low + high) / 2;
    int leftMax = maxSubarrayDivideAndConquer(arr, low, mid);
    int rightMax = maxSubarrayDivideAndConquer(arr, mid + 1, high);
    int crossMax = maxCrossingSum(arr, low, mid, high);
    return max(max(leftMax, rightMax), crossMax);
}"""

class BfAnimationWindow(tk.Toplevel):
    def __init__(self, master, arr):
        super().__init__(master)
        self.title("Brute Force Animation")
        self.geometry("1100x500")
        self.configure(bg="#2b2b2b")
        
        self.arr = arr
        
        if len(self.arr) > 15:
            self.arr = self.arr[:15]
            messagebox.showinfo("Animation Scaled", "Array truncated to the first 15 elements for clear visualization.", parent=self)
            
        controls = ttk.Frame(self, style="TFrame")
        controls.pack(pady=10)
        
        ttk.Button(controls, text="🔄 Restart", command=self.restart).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls, text="⏮ Prev Step", command=self.prev_step).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls, text="⏸ Pause / ▶ Play", command=self.toggle_play).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls, text="⏭ Next Step", command=self.step).pack(side=tk.LEFT, padx=5)
        
        main_pane = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        code_frame = ttk.Frame(main_pane)
        main_pane.add(code_frame, weight=1)
        
        ttk.Label(code_frame, text="Executing C++ Code:", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, pady=(0,5))
        self.code_text = tk.Text(code_frame, bg="#1e1e1e", fg="#a9b7c6", font=("Consolas", 11), width=40)
        self.code_text.pack(fill=tk.BOTH, expand=True)
        self.code_text.insert("1.0", BF_CODE)
        self.code_text.config(state="disabled")
        self.code_text.tag_configure("highlight", background="#4a4a4a", foreground="#4dd0e1")
        
        self.code_map = {
            "outer": ("5.0", "7.0"),
            "inner": ("7.0", "10.0"),
            "new_max": ("10.0", "11.0")
        }

        anim_frame = ttk.Frame(main_pane)
        main_pane.add(anim_frame, weight=3)

        self.info_lbl = ttk.Label(anim_frame, text="Starting animation...", font=("Segoe UI", 14, "bold"), background="#2b2b2b", foreground="#4dd0e1")
        self.info_lbl.pack(pady=5)
        
        self.stats_lbl = ttk.Label(anim_frame, text="", font=("Segoe UI", 12), background="#2b2b2b", foreground="white")
        self.stats_lbl.pack(pady=5)
        
        self.canvas = tk.Canvas(anim_frame, bg="#2b2b2b", highlightthickness=0, height=200)
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=10)

        self.script = []
        self.generate_bf_script()
            
        self.step_idx = 0
        self.playing = True
        self.delay = 600
        
        self.draw_array()
        self.after(500, self.animate)

    def draw_array(self, highlights=None, colors=None):
        self.canvas.delete("all")
        if not highlights: highlights = []
        if not colors: colors = {}
        
        n = len(self.arr)
        if n == 0: return
        self.canvas.update_idletasks()
        w = self.canvas.winfo_width()
        if w < 10: w = 800
        
        box_w = min(60, w / n)
        total_w = box_w * n
        start_x = (w - total_w) / 2
        
        for i, val in enumerate(self.arr):
            x0 = start_x + i * box_w
            y0 = 50
            x1 = x0 + box_w
            y1 = 120
            
            fill = colors.get(i, "#3c3f41")
            outline = "#ffffff" if i in highlights else "#757575"
            width = 3 if i in highlights else 1
            
            self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=width)
            self.canvas.create_text((x0+x1)/2, (y0+y1)/2, text=str(val), fill="white", font=("Consolas", 14, "bold"))
            self.canvas.create_text((x0+x1)/2, y1+20, text=str(i), fill="#9e9e9e", font=("Consolas", 10))

    def highlight_code(self, state_key):
        self.code_text.config(state="normal")
        self.code_text.tag_remove("highlight", "1.0", tk.END)
        if state_key in self.code_map:
            start, end = self.code_map[state_key]
            self.code_text.tag_add("highlight", start, end)
            self.code_text.see(start)
        self.code_text.config(state="disabled")

    def animate(self):
        if self.playing:
            self.step()
        if self.playing and self.step_idx < len(self.script):
            self.after(self.delay, self.animate)

    def toggle_play(self):
        self.playing = not self.playing
        if self.playing:
            self.animate()

    def prev_step(self):
        self.playing = False
        if self.step_idx > 1:
            self.step_idx -= 2
            self.step()
        elif self.step_idx == 1:
            self.step_idx = 0
            self.draw_array()
            self.info_lbl.config(text="Ready to start.")
            self.stats_lbl.config(text="")
            self.code_text.config(state="normal")
            self.code_text.tag_remove("highlight", "1.0", tk.END)
            self.code_text.config(state="disabled")
            
    def restart(self):
        self.playing = False
        self.step_idx = 0
        self.draw_array()
        self.info_lbl.config(text="Ready to start.")
        self.stats_lbl.config(text="")
        self.code_text.config(state="normal")
        self.code_text.tag_remove("highlight", "1.0", tk.END)
        self.code_text.config(state="disabled")

    def step(self):
        if self.step_idx >= len(self.script):
            self.playing = False
            self.info_lbl.config(text="✅ Animation Complete!")
            return
            
        action = self.script[self.step_idx]
        self.step_idx += 1
        
        colors = {}
        highlights = []
        text = ""
        stats = ""
        
        i, j, curr_sum, m_sum, bs, be, state = action
        
        if bs != -1 and be != -1:
            for k in range(bs, be + 1):
                colors[k] = "#388e3c" 
                
        if state == "outer":
            colors[i] = "#1976d2" 
            text = f"Outer Loop: Select starting index i={i}"
            stats = f"Current Max Sum: {m_sum}"
        elif state == "inner":
            for k in range(i, j + 1):
                if k not in colors or colors[k] != "#388e3c":
                    colors[k] = "#f57c00" 
            highlights = [j]
            text = f"Inner Loop: Add arr[{j}] to current subarray sum."
            stats = f"Current Sum: {curr_sum} | Max Sum: {m_sum}"
        elif state == "new_max":
            for k in range(i, j + 1):
                colors[k] = "#4caf50" 
            text = f"🔥 New Maximum Found! (Sum: {curr_sum})"
            stats = f"Updated Max Sum: {curr_sum}"
                
        self.draw_array(highlights, colors)
        self.info_lbl.config(text=text)
        self.highlight_code(state)
        if stats: self.stats_lbl.config(text=stats)

    def generate_bf_script(self):
        n = len(self.arr)
        max_sum = float('-inf')
        best_start, best_end = -1, -1

        for i in range(n):
            self.script.append((i, i, 0, max_sum, best_start, best_end, "outer"))
            current_sum = 0
            for j in range(i, n):
                current_sum += self.arr[j]
                self.script.append((i, j, current_sum, max_sum, best_start, best_end, "inner"))
                if current_sum > max_sum:
                    max_sum = current_sum
                    best_start, best_end = i, j
                    self.script.append((i, j, current_sum, max_sum, best_start, best_end, "new_max"))

class DncTreeAnimationWindow(tk.Toplevel):
    def __init__(self, master, arr):
        super().__init__(master)
        self.title("Divide & Conquer Tree Animation")
        self.geometry("1400x800")
        self.configure(bg="#2b2b2b")
        
        self.arr = arr
        if len(self.arr) > 15:
            self.arr = self.arr[:15]
            messagebox.showinfo("Animation Scaled", "Array truncated to 15 elements for tree visualization.", parent=self)
            
        controls = ttk.Frame(self, style="TFrame")
        controls.pack(pady=10)
        
        ttk.Button(controls, text="🔄 Restart", command=self.restart).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls, text="⏮ Prev Step", command=self.prev_step).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls, text="⏸ Pause / ▶ Play", command=self.toggle_play).pack(side=tk.LEFT, padx=5)
        ttk.Button(controls, text="⏭ Next Step", command=lambda: self.step(True)).pack(side=tk.LEFT, padx=5)
        
        main_pane = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        code_frame = ttk.Frame(main_pane)
        main_pane.add(code_frame, weight=1)
        
        ttk.Label(code_frame, text="Executing C++ Code:", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, pady=(0,5))
        self.code_text = tk.Text(code_frame, bg="#1e1e1e", fg="#a9b7c6", font=("Consolas", 11), width=45)
        self.code_text.pack(fill=tk.BOTH, expand=True)
        self.code_text.insert("1.0", DNC_CODE)
        self.code_text.config(state="disabled")
        self.code_text.tag_configure("highlight", background="#4a4a4a", foreground="#4dd0e1")
        
        self.code_map = {
            "base": ("16.0", "17.0"),
            "split": ("17.0", "20.0"),
            "cross_start": ("20.0", "21.0"),
            "cross_l": ("3.0", "7.0"),
            "cross_r": ("8.0", "12.0"),
            "cross_done": ("12.0", "13.0"),
            "merge": ("21.0", "22.0")
        }

        anim_frame = ttk.Frame(main_pane)
        main_pane.add(anim_frame, weight=3)
        
        self.info_lbl = ttk.Label(anim_frame, text="Starting tree animation...", font=("Segoe UI", 14, "bold"), background="#2b2b2b", foreground="#4dd0e1")
        self.info_lbl.pack(pady=5)
        
        self.canvas = tk.Canvas(anim_frame, bg="#2b2b2b", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.script = []
        self.visible_nodes = {}
        self.generate_dnc_script(0, len(self.arr)-1, 0)
        
        self.step_idx = 0
        self.playing = True
        self.delay = 1000
        
        self.visible_nodes[(0, len(self.arr)-1)] = {"depth": 0, "colors": {}}
        
        self.draw_tree()
        self.after(500, self.animate)

    def draw_tree(self):
        self.canvas.delete("all")
        n = len(self.arr)
        if n == 0: return
        
        self.canvas.update_idletasks()
        w = self.canvas.winfo_width()
        if w < 10: w = 900
        
        box_w = min(50, (w - n*10) / n) if n > 0 else 40
        if box_w < 10: box_w = 40
        x_gap = 10
        y_gap = 90
        total_w = n * box_w + (n-1)*x_gap
        start_x = (w - total_w) / 2
        
        def get_box_x(idx):
            return start_x + idx * (box_w + x_gap)
            
        for (low, high), data in self.visible_nodes.items():
            if "parent" in data:
                plow, phigh = data["parent"]
                if (plow, phigh) in self.visible_nodes:
                    pdepth = self.visible_nodes[(plow, phigh)]["depth"]
                    
                    cx = (get_box_x(low) + get_box_x(high) + box_w) / 2
                    cy = 30 + data["depth"] * y_gap
                    
                    px = (get_box_x(plow) + get_box_x(phigh) + box_w) / 2
                    py = 30 + pdepth * y_gap + box_w
                    
                    self.canvas.create_line(px, py, cx, cy, fill="#757575", width=2)
        
        for (low, high), data in self.visible_nodes.items():
            depth = data["depth"]
            colors = data["colors"]
            
            y0 = 30 + depth * y_gap
            y1 = y0 + box_w
            
            for i in range(low, high + 1):
                x0 = get_box_x(i)
                x1 = x0 + box_w
                
                fill = colors.get(i, "#3c3f41")
                outline = "#ffffff" if colors.get(i) else "#757575"
                width = 2 if colors.get(i) else 1
                
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=width)
                self.canvas.create_text((x0+x1)/2, (y0+y1)/2, text=str(self.arr[i]), fill="white", font=("Consolas", 12, "bold"))
                
            if "sum" in data:
                cx = (get_box_x(low) + get_box_x(high) + box_w) / 2
                self.canvas.create_text(cx, y1 + 15, text=f"Sum: {data['sum']}", fill="#4caf50", font=("Segoe UI", 10, "bold"))

    def highlight_code(self, state_key):
        self.code_text.config(state="normal")
        self.code_text.tag_remove("highlight", "1.0", tk.END)
        if state_key in self.code_map:
            start, end = self.code_map[state_key]
            self.code_text.tag_add("highlight", start, end)
            self.code_text.see(start)
        self.code_text.config(state="disabled")

    def animate(self):
        if self.playing:
            self.step(True)
        if self.playing and self.step_idx < len(self.script):
            self.after(self.delay, self.animate)

    def toggle_play(self):
        self.playing = not self.playing
        if self.playing:
            self.animate()

    def prev_step(self):
        self.playing = False
        if self.step_idx > 0:
            target = self.step_idx - 1
            self.reset_and_jump_to(target)
            
    def restart(self):
        self.playing = False
        self.reset_and_jump_to(0)
        
    def reset_and_jump_to(self, target_idx):
        self.step_idx = 0
        self.visible_nodes = {(0, len(self.arr)-1): {"depth": 0, "colors": {}}}
        self.info_lbl.config(text="Ready to start.")
        
        if target_idx == 0:
            self.draw_tree()
            self.code_text.config(state="normal")
            self.code_text.tag_remove("highlight", "1.0", tk.END)
            self.code_text.config(state="disabled")
            return
            
        for _ in range(target_idx - 1):
            self.step(draw=False)
            
        self.step(draw=True)

    def step(self, draw=True):
        if self.step_idx >= len(self.script):
            self.playing = False
            self.info_lbl.config(text="✅ Tree Animation Complete!")
            return
            
        action = self.script[self.step_idx]
        self.step_idx += 1
        
        atype = action["type"]
        low, high = action["low"], action["high"]
        depth = action["depth"]
        text = ""
        
        if atype == "split":
            mid = action["mid"]
            self.visible_nodes[(low, mid)] = {"depth": depth + 1, "colors": {}, "parent": (low, high)}
            self.visible_nodes[(mid + 1, high)] = {"depth": depth + 1, "colors": {}, "parent": (low, high)}
            
            for k in range(low, mid + 1): self.visible_nodes[(low, high)]["colors"][k] = "#1976d2"
            for k in range(mid + 1, high + 1): self.visible_nodes[(low, high)]["colors"][k] = "#f57c00"
            text = f"Divide: Splitting array at mid={mid}."
            
        elif atype == "base":
            self.visible_nodes[(low, high)]["colors"][low] = "#9c27b0"
            self.visible_nodes[(low, high)]["sum"] = action["val"]
            text = f"Base Case: Single element {action['val']} at index {low}."
            
        elif atype == "cross_start":
            for k in range(low, high + 1): self.visible_nodes[(low, high)]["colors"][k] = "#3c3f41"
            text = f"Combine: Finding max crossing subarray around mid={action['mid']}."
            
        elif atype == "cross_l":
            i = action["i"]
            self.visible_nodes[(low, high)]["colors"][i] = "#e91e63"
            text = f"Combine (Left): Checking element {i}. Sum={action['sum']}"
            
        elif atype == "cross_r":
            i = action["i"]
            self.visible_nodes[(low, high)]["colors"][i] = "#e91e63"
            text = f"Combine (Right): Checking element {i}. Sum={action['sum']}"
            
        elif atype == "cross_done":
            olow, ohigh = action["orig_low"], action["orig_high"]
            for k in range(olow, ohigh + 1): self.visible_nodes[(olow, ohigh)]["colors"][k] = "#3c3f41"
            for k in range(low, high + 1): self.visible_nodes[(olow, ohigh)]["colors"][k] = "#e91e63"
            text = f"Combine Done: Crossing Subarray found! (Sum: {action['sum']})"
            
        elif atype == "merge":
            olow, ohigh = action["orig_low"], action["orig_high"]
            for k in range(olow, ohigh + 1): self.visible_nodes[(olow, ohigh)]["colors"][k] = "#3c3f41"
            for k in range(low, high + 1): self.visible_nodes[(olow, ohigh)]["colors"][k] = "#4caf50"
            self.visible_nodes[(olow, ohigh)]["sum"] = action["sum"]
            text = f"Conquer: Best subarray for this branch found! (Sum: {action['sum']})"

        if draw:
            self.draw_tree()
            self.info_lbl.config(text=text)
            self.highlight_code(atype)

    def generate_dnc_script(self, low, high, depth):
        if low == high:
            self.script.append({"type": "base", "low": low, "high": high, "depth": depth, "val": self.arr[low]})
            return self.arr[low], low, high
            
        mid = (low + high) // 2
        self.script.append({"type": "split", "low": low, "mid": mid, "high": high, "depth": depth})
        
        left_sum, ll, lh = self.generate_dnc_script(low, mid, depth + 1)
        right_sum, rl, rh = self.generate_dnc_script(mid + 1, high, depth + 1)
        
        self.script.append({"type": "cross_start", "low": low, "mid": mid, "high": high, "depth": depth})
        
        sum_val = 0
        left_max = float('-inf')
        max_l = mid
        for i in range(mid, low - 1, -1):
            sum_val += self.arr[i]
            if sum_val > left_max:
                left_max = sum_val
                max_l = i
            self.script.append({"type": "cross_l", "i": i, "mid": mid, "sum": sum_val, "low": low, "high": high, "depth": depth})
            
        sum_val = 0
        right_max = float('-inf')
        max_r = mid + 1
        for i in range(mid + 1, high + 1):
            sum_val += self.arr[i]
            if sum_val > right_max:
                right_max = sum_val
                max_r = i
            self.script.append({"type": "cross_r", "i": i, "mid": mid, "sum": sum_val, "low": low, "high": high, "depth": depth})
            
        cross_sum = left_max + right_max
        self.script.append({"type": "cross_done", "low": max_l, "high": max_r, "sum": cross_sum, "orig_low": low, "orig_high": high, "depth": depth})
        
        if left_sum >= right_sum and left_sum >= cross_sum:
            self.script.append({"type": "merge", "low": ll, "high": lh, "sum": left_sum, "orig_low": low, "orig_high": high, "depth": depth})
            return left_sum, ll, lh
        elif right_sum >= left_sum and right_sum >= cross_sum:
            self.script.append({"type": "merge", "low": rl, "high": rh, "sum": right_sum, "orig_low": low, "orig_high": high, "depth": depth})
            return right_sum, rl, rh
        else:
            self.script.append({"type": "merge", "low": max_l, "high": max_r, "sum": cross_sum, "orig_low": low, "orig_high": high, "depth": depth})
            return cross_sum, max_l, max_r

class MaximumSubarrayApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Maximum Subarray Problem Analyzer - AI Feedback Edition")
        self.root.geometry("1100x850")
        self.root.configure(bg="#2b2b2b")

        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        bg_color = "#2b2b2b"
        fg_color = "#ffffff"
        accent_color = "#4CAF50" 
        frame_bg = "#3c3f41"
        
        self.style.configure("TFrame", background=bg_color)
        self.style.configure("Card.TFrame", background=frame_bg)
        self.style.configure("TLabel", background=bg_color, foreground=fg_color, font=("Segoe UI", 11))
        self.style.configure("Card.TLabel", background=frame_bg, foreground=fg_color, font=("Segoe UI", 10))
        self.style.configure("Header.TLabel", background=bg_color, font=("Segoe UI", 18, "bold"), foreground=accent_color)
        self.style.configure("ResultTitle.TLabel", background=frame_bg, font=("Segoe UI", 12, "bold"), foreground="#4dd0e1")
        self.style.configure("Result.TLabel", background=frame_bg, font=("Consolas", 10), foreground="#a5d6a7")
        self.style.configure("Warning.TLabel", background=bg_color, font=("Segoe UI", 10, "italic"), foreground="#ffca28")
        
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6, background="#007acc", foreground="#ffffff")
        self.style.map("TButton", background=[("active", "#005999")])
        
        self.style.configure("TLabelframe", background=bg_color, foreground=fg_color)
        self.style.configure("TLabelframe.Label", background=bg_color, foreground=fg_color, font=("Segoe UI", 12, "bold"))

        self.current_arr = []
        self.canvas_widget = None
        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(main_frame, text="Maximum Subarray Analysis & Live Graph", style="Header.TLabel")
        title_label.pack(pady=(0, 10))

        top_pane = ttk.Frame(main_frame)
        top_pane.pack(fill=tk.X, pady=(0, 10))
        
        input_frame = ttk.LabelFrame(top_pane, text=" Data Input ", padding="10")
        input_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        ttk.Label(input_frame, text="Custom Array:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.array_entry = ttk.Entry(input_frame, width=35, font=("Consolas", 11))
        self.array_entry.insert(0, "-2, 1, -3, 4, -1, 2, 1, -5, 8")
        self.array_entry.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
        ttk.Button(input_frame, text="Run Custom", command=self.run_custom).grid(row=0, column=2, padx=5, pady=5)

        ttk.Label(input_frame, text="Random Size (n):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.size_entry = ttk.Entry(input_frame, width=10, font=("Consolas", 11))
        self.size_entry.insert(0, "15")
        self.size_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        ttk.Button(input_frame, text="Run Random", command=self.run_random).grid(row=1, column=2, padx=5, pady=5)
        
        input_frame.columnconfigure(1, weight=1)

        results_container = ttk.Frame(top_pane)
        results_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        bf_card = ttk.Frame(results_container, style="Card.TFrame", padding="10")
        bf_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        ttk.Label(bf_card, text="Brute Force O(n²)", style="ResultTitle.TLabel").pack(anchor=tk.W)
        self.bf_sum_lbl = ttk.Label(bf_card, text="Max Sum: -", style="Card.TLabel")
        self.bf_sum_lbl.pack(anchor=tk.W, pady=2)
        self.bf_subarr_lbl = ttk.Label(bf_card, text="Subarray: []", style="Result.TLabel")
        self.bf_subarr_lbl.pack(anchor=tk.W, pady=2)
        self.bf_ops_lbl = ttk.Label(bf_card, text="Operations: 0", style="Card.TLabel")
        self.bf_ops_lbl.pack(anchor=tk.W, pady=2)
        ttk.Button(bf_card, text="🎬 Visualize BF", command=self.visualize_bf).pack(anchor=tk.W, pady=(10, 0))

        dc_card = ttk.Frame(results_container, style="Card.TFrame", padding="10")
        dc_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        ttk.Label(dc_card, text="Divide & Conquer O(n log n)", style="ResultTitle.TLabel").pack(anchor=tk.W)
        self.dc_sum_lbl = ttk.Label(dc_card, text="Max Sum: -", style="Card.TLabel")
        self.dc_sum_lbl.pack(anchor=tk.W, pady=2)
        self.dc_subarr_lbl = ttk.Label(dc_card, text="Subarray: []", style="Result.TLabel")
        self.dc_subarr_lbl.pack(anchor=tk.W, pady=2)
        self.dc_ops_lbl = ttk.Label(dc_card, text="Operations: 0", style="Card.TLabel")
        self.dc_ops_lbl.pack(anchor=tk.W, pady=2)
        ttk.Button(dc_card, text="🎬 Visualize D&C Tree", command=self.visualize_dc).pack(anchor=tk.W, pady=(10, 0))

        analysis_frame = ttk.LabelFrame(main_frame, text=" 🧠 Comprehensive Paper Analysis ", padding="15")
        analysis_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.analysis_lbl = ttk.Label(analysis_frame, text="Run a test to see the detailed paper-based analysis here.", style="Card.TLabel", wraplength=1000, justify="left")
        self.analysis_lbl.pack(anchor=tk.W, fill=tk.X)

        self.graph_frame = ttk.LabelFrame(main_frame, text=" 📈 Live Performance Growth (Dynamically Updated) ", padding="5")
        self.graph_frame.pack(fill=tk.BOTH, expand=True)

        if not MATPLOTLIB_AVAILABLE:
            ttk.Label(self.graph_frame, text="⚠️ Install 'matplotlib' to view the embedded growth graph.", style="Warning.TLabel").pack(pady=20)

    def parse_input(self):
        try:
            arr_str = self.array_entry.get()
            arr = [int(x.strip()) for x in arr_str.split(",") if x.strip()]
            if not arr: raise ValueError
            return arr
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter valid comma-separated integers.")
            return None

    def run_custom(self):
        arr = self.parse_input()
        if arr is not None: self.execute_algorithms(arr)

    def run_random(self):
        try:
            size = int(self.size_entry.get())
            if size <= 0 or size > 3000: raise ValueError
            arr = [random.randint(-100, 100) for _ in range(size)]
            self.array_entry.delete(0, tk.END)
            self.array_entry.insert(0, ", ".join(map(str, arr[:15])) + (", ..." if size > 15 else ""))
            self.execute_algorithms(arr)
        except ValueError:
            messagebox.showerror("Invalid Size", "Please enter a valid size (1-3000).")

    def visualize_bf(self):
        if not self.current_arr:
            messagebox.showwarning("No Data", "Please run a test first.")
            return
        BfAnimationWindow(self.root, self.current_arr)

    def visualize_dc(self):
        if not self.current_arr:
            messagebox.showwarning("No Data", "Please run a test first.")
            return
        DncTreeAnimationWindow(self.root, self.current_arr)

    def execute_algorithms(self, arr):
        self.current_arr = arr
        n = len(arr)

        def format_arr(a):
            if len(a) > 10: return f"[{', '.join(map(str, a[:5]))} ... {', '.join(map(str, a[-5:]))}] (len: {len(a)})"
            return str(a)

        # Brute Force
        bf_sum, bf_ops, bf_subarr = max_subarray_brute_force(arr)
        self.bf_sum_lbl.config(text=f"Max Sum: {bf_sum}")
        self.bf_subarr_lbl.config(text=f"Subarray: {format_arr(bf_subarr)}")
        self.bf_ops_lbl.config(text=f"Operations: {bf_ops:,}")

        # Divide and Conquer
        dc_ops = [0]
        dc_sum, low, high = max_subarray_divide_and_conquer(arr, 0, n - 1, dc_ops) if n > 0 else (0, 0, -1)
        dc_subarr = arr[low:high+1] if n > 0 else []
        self.dc_sum_lbl.config(text=f"Max Sum: {dc_sum}")
        self.dc_subarr_lbl.config(text=f"Subarray: {format_arr(dc_subarr)}")
        self.dc_ops_lbl.config(text=f"Operations: {dc_ops[0]:,}")

        # Comprehensive AI Feedback based on paper
        if bf_ops > dc_ops[0]:
            diff = bf_ops - dc_ops[0]
            efficiency = bf_ops / dc_ops[0] if dc_ops[0] else 0
            feedback = (
                f"📊 TEST SUMMARY (n={n}): Divide & Conquer outperformed Brute Force by {diff:,} operations ({efficiency:.1f}x faster).\n\n"
                f"🧠 THEORETICAL ANALYSIS (From Paper):\n"
                f"• Growth Rate: Because n={n} is beyond the crossover point (n ≈ 9), Divide & Conquer's O(n log n) efficiency dominates Brute Force's O(n²).\n"
                f"• Scalability: As noted in Section V, Divide & Conquer scales efficiently for large datasets. Brute Force computations grow rapidly and redundantly.\n"
                f"• Memory Trade-off: While Divide & Conquer is faster here, remember it uses O(log n) space for recursive stack calls. Brute Force maintains O(1) constant extra memory."
            )
        elif dc_ops[0] > bf_ops:
            diff = dc_ops[0] - bf_ops
            efficiency = dc_ops[0] / bf_ops if bf_ops else 0
            feedback = (
                f"📊 TEST SUMMARY (n={n}): Brute Force was actually faster, saving {diff:,} operations ({efficiency:.1f}x more efficient).\n\n"
                f"🧠 THEORETICAL ANALYSIS (From Paper):\n"
                f"• Crossover Point: Your array size (n={n}) is within the threshold where Brute Force excels (n ≤ 9).\n"
                f"• Why?: Section VII of the paper states Brute Force has minimal overhead for small inputs. Divide & Conquer suffers from additional computational costs here due to recursive calls and crossing subarrays.\n"
                f"• Memory Advantage: Brute Force is doubly advantageous here, using only O(1) space, avoiding recursion entirely."
            )
        else:
            feedback = (
                f"📊 TEST SUMMARY (n={n}): A tie! Both algorithms completed in {bf_ops:,} operations.\n\n"
                f"🧠 THEORETICAL ANALYSIS (From Paper):\n"
                f"• The Crossover: You have hit the exact theoretical intersection point (around n ≈ 9) where the recursive overhead of Divide & Conquer matches the nested iterations of Brute Force.\n"
                f"• Scalability Rule: If you add even a few more elements, Divide & Conquer will rapidly become the better choice for time complexity."
            )
            
        self.analysis_lbl.config(text=feedback)
        
        self.root.after(100, self.update_embedded_graph)

    def update_embedded_graph(self):
        if not MATPLOTLIB_AVAILABLE or not self.current_arr:
            return
            
        n_current = len(self.current_arr)
        n_max = max(n_current, 15)
        
        step = max(1, n_max // 15)
        sizes = list(range(2, n_max + step, step))
        if n_max not in sizes:
            sizes.append(n_max)
            sizes.sort()

        bf_ops_list = []
        dc_ops_list = []

        for size in sizes:
            dummy_arr = [random.randint(-50, 50) for _ in range(size)]
            
            _, bf_ops, _ = max_subarray_brute_force(dummy_arr)
            bf_ops_list.append(bf_ops)
            
            dc_ops = [0]
            max_subarray_divide_and_conquer(dummy_arr, 0, size - 1, dc_ops)
            dc_ops_list.append(dc_ops[0])

        if self.canvas_widget:
            self.canvas_widget.destroy()

        fig, ax = plt.subplots(figsize=(10, 3.5))
        fig.patch.set_facecolor('#3c3f41')
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        
        ax.axvspan(0, 9, color='#ffeb3b', alpha=0.1, label='Brute Force Optimal Zone (n≤9)')
        ax.axvline(x=n_current, color='#4dd0e1', linestyle='--', label=f'Current Test (n={n_current})')

        ax.plot(sizes, bf_ops_list, label="Brute Force O(n²)", color="#ff5252", marker=".", linewidth=2)
        ax.plot(sizes, dc_ops_list, label="Divide & Conquer O(n log n)", color="#448aff", marker=".", linewidth=2)
        
        ax.set_title(f"Live Operation Growth (Plotted up to n={n_max})", fontsize=11)
        ax.set_xlabel("Input Size (n)", fontsize=10)
        ax.set_ylabel("Total Operations", fontsize=10)
        
        legend = ax.legend(fontsize=9, facecolor='#2b2b2b', edgecolor='#3c3f41', loc='upper left')
        for text in legend.get_texts():
            text.set_color('white')

        ax.grid(True, linestyle='--', alpha=0.2, color='white')
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        canvas.draw()
        self.canvas_widget = canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True)


# --- Algorithm Implementations ---

def max_subarray_brute_force(arr):
    n = len(arr)
    max_sum = float('-inf')
    operations = 0
    best_start, best_end = 0, -1

    if n == 0: return 0, 0, []

    for i in range(n):
        current_sum = 0
        for j in range(i, n):
            current_sum += arr[j]
            operations += 1
            if current_sum > max_sum:
                max_sum = current_sum
                best_start, best_end = i, j

    return max_sum, operations, arr[best_start:best_end+1]

def max_crossing_sum(arr, low, mid, high, ops):
    sum_val = 0
    left_sum = float('-inf')
    max_left = mid

    for i in range(mid, low - 1, -1):
        sum_val += arr[i]
        ops[0] += 1
        if sum_val > left_sum:
            left_sum = sum_val
            max_left = i

    sum_val = 0
    right_sum = float('-inf')
    max_right = mid + 1

    for i in range(mid + 1, high + 1):
        sum_val += arr[i]
        ops[0] += 1
        if sum_val > right_sum:
            right_sum = sum_val
            max_right = i

    return left_sum + right_sum, max_left, max_right

def max_subarray_divide_and_conquer(arr, low, high, ops):
    ops[0] += 1
    if low == high: return arr[low], low, high

    mid = (low + high) // 2

    left_sum, left_low, left_high = max_subarray_divide_and_conquer(arr, low, mid, ops)
    right_sum, right_low, right_high = max_subarray_divide_and_conquer(arr, mid + 1, high, ops)
    cross_sum, cross_low, cross_high = max_crossing_sum(arr, low, mid, high, ops)

    if left_sum >= right_sum and left_sum >= cross_sum: return left_sum, left_low, left_high
    elif right_sum >= left_sum and right_sum >= cross_sum: return right_sum, right_low, right_high
    else: return cross_sum, cross_low, cross_high

if __name__ == "__main__":
    root = tk.Tk()
    app = MaximumSubarrayApp(root)
    app.run_custom()
    root.mainloop()
