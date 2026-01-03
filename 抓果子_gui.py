import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import random
import math

# --- Game Logic Functions (Keep unchanged) ---

def to_binary(num):
    return bin(num)[2:]

def calculate_nim_sum(piles):
    nim_sum = 0
    for pile in piles:
        nim_sum ^= pile
    return nim_sum

def optimal_move(piles):
    nim_sum = calculate_nim_sum(piles)
    if nim_sum == 0:
        return None
    for i, pile in enumerate(piles):
        target = pile ^ nim_sum
        if target < pile:
            return (i, pile - target)
    return None

# --- Modern Style Constants ---
COLORS = {
    "bg": "#F0F2F5",          # Light Grey Background
    "card_bg": "#FFFFFF",     # White Card
    "primary": "#1890FF",     # Blue
    "primary_hover": "#40A9FF",
    "secondary": "#52C41A",   # Green
    "danger": "#FF4D4F",      # Red
    "text_main": "#1F1F1F",   # Almost Black
    "text_sec": "#8C8C8C",    # Grey Text
    "accent": "#FAAD14",      # Yellow/Orange
    "fruit": "#FF6B6B",       # Fruit Color
    "fruit_outline": "#D4380D"
}

FONT_MAIN = ("Segoe UI", 12)
FONT_HEADER = ("Segoe UI", 24, "bold")
FONT_SUBHEADER = ("Segoe UI", 16, "bold")
FONT_MONO = ("Consolas", 10)

class ModernButton(tk.Button):
    """Custom Flat Button"""
    def __init__(self, master, **kw):
        bg_color = kw.pop("bg", COLORS["primary"])
        fg_color = kw.pop("fg", "white")
        super().__init__(master, **kw)
        self.config(
            bg=bg_color, fg=fg_color, 
            font=("Segoe UI", 11, "bold"),
            relief="flat", 
            activebackground=COLORS["primary_hover"],
            activeforeground="white",
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2"
        )

class NimGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ 抓果子 Pro - Nim Game")
        self.root.geometry("900x700")
        self.root.configure(bg=COLORS["bg"])
        
        # Configure Styles for TTK
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TFrame", background=COLORS["bg"])
        style.configure("Card.TFrame", background=COLORS["card_bg"], relief="flat")
        
        self.piles = []
        self.mode = "2"
        self.turn = "user1"
        self.n = 20
        self.m = 3
        
        self.main_container = tk.Frame(self.root, bg=COLORS["bg"])
        self.main_container.pack(fill="both", expand=True, padx=40, pady=40)
        
        self.show_setup_screen()

    def clear_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def show_rules(self):
        rules_text = (
            "1. 🎯 目标：拿走最后一个果子的玩家获胜。\n\n"
            "2. 🎲 流程：\n"
            "   - 游戏开始时有若干堆果子。\n"
            "   - 两位玩家轮流行动。\n\n"
            "3. ✋ 规则：\n"
            "   - 每次必须从【某一堆】中拿走【至少一个】果子。\n"
            "   - 可以拿走一堆中的全部果子。\n"
            "   - 不能跨堆拿取，也不能不拿。\n\n"
            "💡 小贴士：观察二进制位（Bin），利用异或和策略可以必胜哦！"
        )
        
        # Create Custom Dialog
        top = tk.Toplevel(self.root)
        top.title("📜 游戏规则 (Game Rules)")
        top.geometry("600x500")
        top.configure(bg=COLORS["card_bg"])
        top.resizable(False, False)
        
        # Center it relative to root
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 300
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 250
        top.geometry(f"+{x}+{y}")
        
        # Header
        tk.Label(top, text="📜 游戏规则", font=FONT_HEADER, bg=COLORS["card_bg"], fg=COLORS["text_main"]).pack(pady=20)
        
        # Content (Scrollable Text or Label)
        # Using Text widget for better control over layout and wrapping, but Label is fine too.
        # Let's use a Label with wraplength
        
        content_frame = tk.Frame(top, bg=COLORS["card_bg"], padx=30, pady=10)
        content_frame.pack(fill="both", expand=True)
        
        lbl = tk.Label(content_frame, text=rules_text, font=("Segoe UI", 14), bg=COLORS["card_bg"], fg=COLORS["text_main"], justify="left", wraplength=540)
        lbl.pack(anchor="w")

    def create_card(self, parent, padding=30):
        card = tk.Frame(parent, bg=COLORS["card_bg"], padx=padding, pady=padding)
        # Add a subtle border/shadow effect (simulated with nested frames if needed, but simple for now)
        card.pack(fill="both", expand=True)
        return card

    # --- Setup Screen ---
    def show_setup_screen(self):
        self.clear_container()
        
        # Rules Button (Top Right)
        ModernButton(self.main_container, text="📖 规则", command=self.show_rules, bg=COLORS["accent"], width=8).place(relx=1.0, rely=0.0, x=0, y=0, anchor="ne")

        # Center Card
        setup_card = tk.Frame(self.main_container, bg=COLORS["card_bg"], padx=40, pady=40)
        setup_card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.6)
        
        tk.Label(setup_card, text="🎮 游戏设置", font=FONT_HEADER, bg=COLORS["card_bg"], fg=COLORS["text_main"]).pack(pady=(0, 30))

        # Mode Selection
        mode_frame = tk.Frame(setup_card, bg=COLORS["card_bg"])
        mode_frame.pack(fill="x", pady=10)
        tk.Label(mode_frame, text="对战模式", font=("Segoe UI", 11, "bold"), bg=COLORS["card_bg"], fg=COLORS["text_sec"]).pack(anchor="w")
        
        self.mode_var = tk.StringVar(value="2")
        rb_style = {"bg": COLORS["card_bg"], "font": FONT_MAIN, "activebackground": COLORS["card_bg"], "fg": COLORS["text_main"]}
        
        tk.Radiobutton(mode_frame, text="👥 玩家 vs 玩家", variable=self.mode_var, value="1", **rb_style).pack(anchor="w", padx=20, pady=5)
        tk.Radiobutton(mode_frame, text="🤖 玩家 vs 电脑", variable=self.mode_var, value="2", **rb_style).pack(anchor="w", padx=20, pady=5)

        # Config Selection
        config_frame = tk.Frame(setup_card, bg=COLORS["card_bg"])
        config_frame.pack(fill="x", pady=10)
        tk.Label(config_frame, text="配置方式", font=("Segoe UI", 11, "bold"), bg=COLORS["card_bg"], fg=COLORS["text_sec"]).pack(anchor="w")
        
        self.config_var = tk.StringVar(value="random")
        
        tk.Radiobutton(config_frame, text="🎲 随机生成 (堆数和果数)", variable=self.config_var, value="random", command=self.toggle_pile_entry, **rb_style).pack(anchor="w", padx=20, pady=5)
        tk.Radiobutton(config_frame, text="🔧 自定义 (自行填入)", variable=self.config_var, value="manual", command=self.toggle_pile_entry, **rb_style).pack(anchor="w", padx=20, pady=5)

        # Pile Count Entry (Only for Manual)
        self.pile_entry_frame = tk.Frame(setup_card, bg=COLORS["card_bg"])
        self.pile_entry_frame.pack(fill="x", pady=10)
        
        tk.Label(self.pile_entry_frame, text="堆数量 (M)", font=("Segoe UI", 10), bg=COLORS["card_bg"], fg=COLORS["text_sec"]).pack(anchor="w", padx=20)
        self.m_entry = ttk.Entry(self.pile_entry_frame, font=FONT_MAIN)
        self.m_entry.insert(0, "3")
        self.m_entry.pack(fill="x", padx=20, pady=5)

        self.toggle_pile_entry() # Init state

        ModernButton(setup_card, text="下一步 ➡", command=self.process_setup_step1, bg=COLORS["secondary"]).pack(fill="x", pady=20)

    def toggle_pile_entry(self):
        if self.config_var.get() == "manual":
            self.m_entry.config(state="normal")
            self.m_entry.focus()
        else:
            self.m_entry.delete(0, "end")
            self.m_entry.insert(0, "3")
            self.m_entry.config(state="disabled")

    def process_setup_step1(self):
        self.mode = self.mode_var.get()
        config_type = self.config_var.get()

        if config_type == "random":
            # Random Logic
            self.m = random.randint(3, 6)
            self.n = random.randint(15, 40) # Random total fruits
            
            self.piles = []
            temp_n = self.n
            for _ in range(self.m):
                if temp_n <= 0: pile = 1
                else:
                    max_v = temp_n // (self.m - len(self.piles)) + 1
                    pile = temp_n if len(self.piles) == self.m - 1 else random.randint(1, max(1, max_v))
                self.piles.append(pile)
                temp_n -= pile
            self.piles = [max(1, p) for p in self.piles]
            
            self.turn = "user1"
            self.setup_game_ui()
            
        else:
            # Manual Logic -> Go to Step 2
            try:
                self.m = int(self.m_entry.get())
                if self.m <= 0: raise ValueError
                self.show_pile_setup_screen()
            except ValueError:
                messagebox.showerror("Error", "请输入有效的堆数量 (正整数)！")

    def show_pile_setup_screen(self):
        self.clear_container()
        
        setup_card = tk.Frame(self.main_container, bg=COLORS["card_bg"], padx=40, pady=40)
        setup_card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.7, relheight=0.8)
        
        tk.Label(setup_card, text="🔧 配置每堆果子数量", font=FONT_HEADER, bg=COLORS["card_bg"], fg=COLORS["text_main"]).pack(pady=(0, 20))

        # Scrollable Area for Piles
        canvas = tk.Canvas(setup_card, bg=COLORS["card_bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(setup_card, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=COLORS["card_bg"])
        
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.pile_entries = []
        for i in range(self.m):
            frame = tk.Frame(scroll_frame, bg=COLORS["card_bg"], pady=5)
            frame.pack(fill="x", expand=True)
            
            tk.Label(frame, text=f"第 {i+1} 堆:", font=FONT_MAIN, bg=COLORS["card_bg"], width=10, anchor="e").pack(side="left", padx=10)
            entry = ttk.Entry(frame, font=FONT_MAIN)
            entry.pack(side="left", fill="x", expand=True, padx=10)
            self.pile_entries.append(entry)

        ModernButton(setup_card, text="🚀 开始游戏", command=self.process_setup_step2, bg=COLORS["secondary"]).pack(fill="x", pady=20, side="bottom")

    def process_setup_step2(self):
        self.piles = []
        try:
            for i, entry in enumerate(self.pile_entries):
                val = int(entry.get())
                if val <= 0: raise ValueError
                self.piles.append(val)
            
            self.turn = "user1"
            self.setup_game_ui()
        except ValueError:
            messagebox.showerror("Error", "所有堆的果子数量必须是正整数！")

    def start_game_setup(self):
        # Deprecated by new flow
        pass

    # --- Game UI ---
    def setup_game_ui(self):
        self.clear_container()
        
        # Top Bar (Status)
        top_bar = tk.Frame(self.main_container, bg=COLORS["bg"])
        top_bar.pack(fill="x", pady=(0, 20))
        
        self.status_label = tk.Label(top_bar, text="准备开始...", font=FONT_SUBHEADER, bg=COLORS["bg"], fg=COLORS["primary"])
        self.status_label.pack(side="left")
        
        ModernButton(top_bar, text="⬅ 退出", command=self.show_setup_screen, bg=COLORS["text_sec"], width=10).pack(side="right")

        # Game Board (Canvas)
        self.canvas_frame = tk.Frame(self.main_container, bg=COLORS["card_bg"], padx=10, pady=10)
        self.canvas_frame.pack(fill="both", expand=True, pady=10)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.draw_piles) # Redraw on resize

        # Control Panel
        control_panel = tk.Frame(self.main_container, bg=COLORS["card_bg"], padx=20, pady=20)
        control_panel.pack(fill="x", pady=20)
        
        # Controls
        input_area = tk.Frame(control_panel, bg=COLORS["card_bg"])
        input_area.pack(side="left", fill="x", expand=True)
        
        tk.Label(input_area, text="选择堆:", font=FONT_MAIN, bg=COLORS["card_bg"]).grid(row=0, column=0, padx=10)
        self.pile_var = tk.IntVar(value=1)
        self.pile_spin = tk.Spinbox(input_area, from_=1, to=self.m, textvariable=self.pile_var, font=FONT_MAIN, width=5, bd=1, relief="solid")
        self.pile_spin.grid(row=0, column=1, padx=10)
        
        tk.Label(input_area, text="拿取数量:", font=FONT_MAIN, bg=COLORS["card_bg"]).grid(row=0, column=2, padx=10)
        self.take_entry = ttk.Entry(input_area, font=FONT_MAIN, width=10)
        self.take_entry.grid(row=0, column=3, padx=10)
        
        self.confirm_btn = ModernButton(control_panel, text="确认行动", command=self.player_move)
        self.confirm_btn.pack(side="right", padx=20)

        # Log Area
        self.log_text = tk.Text(self.main_container, height=4, font=FONT_MONO, bg="#2C2C2C", fg="#00FF00", bd=0, padx=10, pady=10)
        self.log_text.pack(fill="x")
        self.log_text.config(state="disabled")

        self.refresh_ui()
        self.check_computer_turn()

    def draw_piles(self, event=None):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        if w <= 1 or h <= 1: return # Not ready
        
        pile_count = len(self.piles)
        row_height = h / pile_count
        
        for i, count in enumerate(self.piles):
            y_center = (i + 0.5) * row_height
            
            # Draw Pile Label
            self.canvas.create_text(50, y_center, text=f"堆 {i+1}", font=("Segoe UI", 14, "bold"), fill=COLORS["text_main"], anchor="w")
            self.canvas.create_text(50, y_center + 25, text=f"Bin: {to_binary(count)}", font=("Consolas", 10), fill=COLORS["text_sec"], anchor="w")
            
            # Draw Fruits
            start_x = 150
            max_width = w - start_x - 50
            
            # Dynamic sizing
            if count > 0:
                fruit_size = min(40, max_width / count - 5)
                fruit_size = max(10, fruit_size) # Min size
                
                for j in range(count):
                    x = start_x + j * (fruit_size + 5)
                    y = y_center
                    r = fruit_size / 2
                    
                    # Shadow
                    self.canvas.create_oval(x-r, y-r+3, x+r, y+r+3, fill="#E0E0E0", outline="")
                    # Fruit Body
                    self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=COLORS["fruit"], outline=COLORS["fruit_outline"], width=1)
                    # Shine
                    self.canvas.create_oval(x-r/2, y-r/1.5, x, y-r/3, fill="#FFB3B3", outline="")

    def log(self, msg):
        self.log_text.config(state="normal")
        self.log_text.insert("end", f"> {msg}\n")
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def refresh_ui(self):
        # Update Status Text
        current_player = "我" if self.turn == "user1" else ("电脑" if self.mode == "2" else "玩家 2")
        color = COLORS["primary"] if self.turn == "user1" else COLORS["danger"]
        self.status_label.config(text=f"当前回合: {current_player}", fg=color)
        
        self.draw_piles()
        self.pile_spin.config(to=len(self.piles))

    # --- Interaction Logic (Same as before) ---
    def player_move(self):
        try:
            pile_idx = int(self.pile_spin.get()) - 1
            take_num = int(self.take_entry.get())
        except ValueError:
            messagebox.showerror("Tip", "请输入数字")
            return

        if not (0 <= pile_idx < len(self.piles)): return
        if self.piles[pile_idx] < take_num or take_num < 1:
            messagebox.showerror("Tip", "数量无效")
            return

        self.piles[pile_idx] -= take_num
        player = "玩家 1" if self.turn == "user1" else "玩家 2"
        self.log(f"{player} 从 堆{pile_idx+1} 拿走 {take_num}")
        
        if self.check_win(): return
        
        self.turn = "user2" if self.turn == "user1" else "user1"
        self.refresh_ui()
        self.check_computer_turn()

    def check_computer_turn(self):
        if self.mode == "2" and self.turn == "user2":
            self.confirm_btn.config(state="disabled", bg=COLORS["text_sec"])
            self.root.after(1000, self.computer_move)
        else:
            self.confirm_btn.config(state="normal", bg=COLORS["primary"])
            # Hint
            opt = optimal_move(self.piles)
            if opt: self.log(f"提示: 赢面策略 -> 堆{opt[0]+1} 拿 {opt[1]}")
            else: self.log("提示: 无论怎么走都可能输 (劣势)")

    def computer_move(self):
        opt = optimal_move(self.piles)
        if opt:
            idx, num = opt
            self.log(f"电脑 (智能) 拿走 堆{idx+1} 的 {num} 个")
        else:
            valid = [i for i, p in enumerate(self.piles) if p > 0]
            idx = random.choice(valid)
            num = random.randint(1, self.piles[idx])
            self.log(f"电脑 (随机) 拿走 堆{idx+1} 的 {num} 个")
        
        self.piles[idx] -= num
        if self.check_win(): return
        
        self.turn = "user1"
        self.refresh_ui()
        self.check_computer_turn()

    def check_win(self):
        if all(p == 0 for p in self.piles):
            winner = "玩家 1" if self.turn == "user1" else ("电脑" if self.mode == "2" else "玩家 2")
            messagebox.showinfo("Game Over", f"🎉 {winner} 获胜!")
            self.show_setup_screen()
            return True
        return False

if __name__ == "__main__":
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except: pass
    
    root = tk.Tk()
    app = NimGameGUI(root)
    root.mainloop()
