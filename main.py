import tkinter as tk
from tkinter import ttk, messagebox
import random, time, datetime
import backend

# ---------------- Sudoku Helper Functions ----------------
def find_empty(grid):
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                return r, c
    return None

def is_valid(grid, row, col, val):
    if val in grid[row]: return False
    for r in range(9):
        if grid[r][col] == val:
            return False
    br, bc = 3 * (row // 3), 3 * (col // 3)
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            if grid[r][c] == val:
                return False
    return True

def solve_board(grid):
    empty = find_empty(grid)
    if not empty: return True
    r, c = empty
    for v in range(1, 10):
        if is_valid(grid, r, c, v):
            grid[r][c] = v
            if solve_board(grid): return True
            grid[r][c] = 0
    return False

def generate_sudoku(difficulty="medium"):
    grid = [[0]*9 for _ in range(9)]

    def fill(grid):
        empty = find_empty(grid)
        if not empty: return True
        r, c = empty
        nums = list(range(1,10))
        random.shuffle(nums)
        for n in nums:
            if is_valid(grid, r, c, n):
                grid[r][c] = n
                if fill(grid): return True
                grid[r][c] = 0
        return False

    fill(grid)
    solution = [row[:] for row in grid]
    removes = {"easy": 36, "medium": 46, "hard": 54}.get(difficulty, 46)
    cells = [(r,c) for r in range(9) for c in range(9)]
    random.shuffle(cells)
    for i in range(removes):
        r, c = cells[i]
        grid[r][c] = 0
    return grid, solution

# ---------------- Game Class ----------------
class SudokuGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Sudoku Adventure ")
        self.root.geometry("1000x800")
        self.root.configure(bg="#f7f7f7")
        self.user = None
        self.grid = None
        self.solution = None
        self.cells = []
        self.start_time = None
        self.hint_cost = 5
        self.level_var = tk.StringVar(value="medium")
        self.create_login_screen()

    # -------- Login & Register --------
    def create_login_screen(self):
        self.clear()
        title = tk.Label(self.root, text="🧩 Sudoku Adventure Deluxe", font=("Comic Sans MS", 36, "bold"), bg="#f7f7f7", fg="#0077b6")
        title.pack(pady=40)

        frame = tk.Frame(self.root, bg="#caf0f8", bd=5, relief="ridge")
        frame.pack(pady=20)

        tk.Label(frame, text="Username:", font=("Arial", 16, "bold"), bg="#caf0f8").grid(row=0, column=0, padx=10, pady=10)
        ent_user = tk.Entry(frame, font=("Arial", 16), width=20)
        ent_user.grid(row=0, column=1)

        tk.Label(frame, text="Password:", font=("Arial", 16, "bold"), bg="#caf0f8").grid(row=1, column=0, padx=10, pady=10)
        ent_pass = tk.Entry(frame, font=("Arial", 16), width=20, show="*")
        ent_pass.grid(row=1, column=1)

        def login():
            u, p = ent_user.get().strip(), ent_pass.get().strip()
            if backend.login_user(u, p):
                self.user = u
                messagebox.showinfo("Welcome", f"Welcome back, {u}!")
                self.dashboard()
            else:
                messagebox.showerror("Error", "Invalid username or password")

        def register():
            u, p = ent_user.get().strip(), ent_pass.get().strip()
            if backend.register_user(u, p):
                messagebox.showinfo("Success", "Registration successful! You can now login.")
            else:
                messagebox.showerror("Error", "Username already exists")

        tk.Button(frame, text="Login", bg="#00b4d8", fg="white", font=("Arial", 14, "bold"), command=login).grid(row=2, column=0, padx=10, pady=10)
        tk.Button(frame, text="Register", bg="#00b4d8", fg="white", font=("Arial", 14, "bold"), command=register).grid(row=2, column=1, padx=10, pady=10)
        tk.Button(self.root, text="Play as Guest", bg="#ffd166", font=("Arial", 14, "bold"), command=self.play_as_guest).pack(pady=20)

    def play_as_guest(self):
        self.user = "Guest"
        self.dashboard()

    # -------- Dashboard --------
    def dashboard(self):
        self.clear()
        stats = backend.get_player_stats(self.user) if self.user != "Guest" else {"coins": 0, "level": 1, "best_time": None}

        tk.Label(self.root, text=f"👤 {self.user} | 💰 {stats['coins']} | 🎯 Level {stats['level']}", font=("Arial", 16, "bold"), bg="#f7f7f7").pack(pady=10)
        tk.Label(self.root, text="Choose Difficulty", font=("Arial", 20, "bold"), bg="#f7f7f7", fg="#023e8a").pack(pady=10)
        ttk.Combobox(self.root, textvariable=self.level_var, values=["easy", "medium", "hard"], font=("Arial", 14), state="readonly").pack()

        btn_frame = tk.Frame(self.root, bg="#f7f7f7")
        btn_frame.pack(pady=30)
        style = {"font": ("Arial", 16, "bold"), "width": 18, "height": 2}

        tk.Button(btn_frame, text="▶ Start Game", bg="#06d6a0", fg="white", command=self.start_game, **style).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="🧩 Create Puzzle", bg="#ffd166", command=self.create_puzzle_gui, **style).grid(row=0, column=1, padx=10)
        tk.Button(btn_frame, text="🏆 Leaderboard", bg="#ffb703", command=self.show_leaderboard, **style).grid(row=0, column=2, padx=10)
        tk.Button(btn_frame, text="📜 How to Play", bg="#8338ec", fg="white", command=self.show_help, **style).grid(row=0, column=3, padx=10)
        tk.Button(self.root, text="🚪 Logout", bg="#ef476f", fg="white", font=("Arial", 14, "bold"), width=12, command=self.create_login_screen).pack(pady=10)

    # -------- Game Window --------
    def start_game(self):
        self.clear()
        self.grid, self.solution = generate_sudoku(self.level_var.get())

        tk.Label(self.root, text="🎮 Sudoku Adventure", font=("Comic Sans MS", 30, "bold"), fg="#0077b6", bg="#f7f7f7").pack(pady=10)

        grid_frame = tk.Frame(self.root, bg="#03045e", bd=4)
        grid_frame.pack(pady=10)
        self.cells = []
        for r in range(9):
            row = []
            for c in range(9):
                e = tk.Entry(grid_frame, width=3, font=("Arial", 20, "bold"), justify="center", bd=3)
                e.grid(row=r, column=c, padx=2, pady=2)
                if self.grid[r][c] != 0:
                    e.insert(0, str(self.grid[r][c]))
                    e.config(state="disabled", disabledbackground="#ade8f4")
                row.append(e)
            self.cells.append(row)

        btn_frame = tk.Frame(self.root, bg="#f7f7f7")
        btn_frame.pack(pady=10)
        style = {"font": ("Arial", 14, "bold"), "width": 14, "height": 1}
        tk.Button(btn_frame, text="Hint 💡", bg="#8338ec", fg="white", command=self.use_hint, **style).grid(row=0, column=0, padx=8)
        tk.Button(btn_frame, text="Solve 🧠", bg="#ffd166", command=self.solve_fill, **style).grid(row=0, column=1, padx=8)
        tk.Button(btn_frame, text="Submit ✅", bg="#06d6a0", command=self.submit, **style).grid(row=0, column=2, padx=8)
        tk.Button(btn_frame, text="Reset ♻", bg="#ef476f", fg="white", command=self.reset_entries, **style).grid(row=0, column=3, padx=8)
        tk.Button(btn_frame, text="⬅ Back", bg="#118ab2", fg="white", command=self.dashboard, **style).grid(row=0, column=4, padx=8)

        self.start_time = time.time()

    def use_hint(self):
        if self.user == "Guest":
            messagebox.showinfo("Hint", "Login to use hints!")
            return
        stats = backend.get_player_stats(self.user)
        if stats["coins"] < self.hint_cost:
            messagebox.showwarning("Hint", "Not enough coins!")
            return
        empties = [(r, c) for r in range(9) for c in range(9) if self.cells[r][c].get().strip() == ""]
        if not empties: return
        r, c = random.choice(empties)
        self.cells[r][c].insert(0, str(self.solution[r][c]))
        self.cells[r][c].config(state="disabled", disabledbackground="#ffd6a5")
        backend.update_coins(self.user, -self.hint_cost)
        messagebox.showinfo("Hint", f"Hint used (-{self.hint_cost} 💰)!")

    def solve_fill(self):
        for r in range(9):
            for c in range(9):
                if self.cells[r][c].get() == "":
                    self.cells[r][c].insert(0, str(self.solution[r][c]))
                    self.cells[r][c].config(state="disabled", disabledbackground="#d9ed92")

    def reset_entries(self):
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] == 0:
                    self.cells[r][c].config(state="normal", bg="white")
                    self.cells[r][c].delete(0, tk.END)

    def submit(self):
        for r in range(9):
            for c in range(9):
                val = self.cells[r][c].get().strip()
                if not val or not val.isdigit() or int(val) != self.solution[r][c]:
                    messagebox.showerror("Incorrect", "Try again! Some values are wrong.")
                    return
        elapsed = int(time.time() - self.start_time)
        coins = 20
        if self.user != "Guest":
            backend.update_coins(self.user, coins)
            backend.save_best_time(self.user, elapsed)
        messagebox.showinfo("🎉 Success!", f"Puzzle solved in {elapsed}s!\nEarned {coins} 💰")
        self.dashboard()

    # -------- Create Puzzle --------
    def create_puzzle_gui(self):
        self.clear()
        tk.Label(self.root, text="🧩 Create Your Puzzle", font=("Comic Sans MS", 28, "bold"), fg="#03045e", bg="#f7f7f7").pack(pady=10)
        grid_frame = tk.Frame(self.root, bg="#023e8a", bd=4)
        grid_frame.pack(pady=10)
        self.cells = []
        for r in range(9):
            row = []
            for c in range(9):
                e = tk.Entry(grid_frame, width=3, font=("Arial", 20, "bold"), justify="center", bd=3, bg="white")
                e.grid(row=r, column=c, padx=2, pady=2)
                row.append(e)
            self.cells.append(row)
        tk.Button(self.root, text="💾 Save Puzzle", bg="#06d6a0", fg="white", font=("Arial", 16, "bold"), command=self.save_custom_puzzle).pack(pady=15)
        tk.Button(self.root, text="⬅ Back", bg="#ef476f", fg="white", font=("Arial", 16, "bold"), command=self.dashboard).pack(pady=10)

    def save_custom_puzzle(self):
        grid = [[self.cells[r][c].get().strip() or "0" for c in range(9)] for r in range(9)]
        backend.save_custom_puzzle(self.user, grid)
        messagebox.showinfo("Saved", "Your custom puzzle has been saved!")
        self.dashboard()

    # -------- Help & Leaderboard --------
    def show_help(self):
        win = tk.Toplevel(self.root)
        win.title("📜 How to Play")
        win.geometry("650x500")
        win.configure(bg="#e6f7ff")
        tk.Label(win, text="HOW TO PLAY", font=("Impact", 28), bg="#e6f7ff", fg="#03045e").pack(pady=15)
        rules = [
            "1️⃣ Fill all 9x9 cells with numbers 1–9.",
            "2️⃣ Each row, column, and box must have all digits 1–9.",
            "3️⃣ Use Hint 💡 to reveal one number (-5 💰).",
            "4️⃣ Earn coins 💰 for each completed puzzle!",
            "5️⃣ Use Create Puzzle to make your own challenges.",
            "6️⃣ Compete on the Leaderboard 🏆!"
        ]
        for r in rules:
            tk.Label(win, text=r, bg="#e6f7ff", font=("Arial", 14)).pack(anchor="w", padx=20, pady=3)
        tk.Button(win, text="Got it! ✅", bg="#06d6a0", fg="black", font=("Arial", 14, "bold"), command=win.destroy).pack(pady=20)

    def show_leaderboard(self):
        rows = backend.get_leaderboard()
        win = tk.Toplevel(self.root)
        win.title("🏆 Leaderboard")
        win.geometry("600x400")
        win.configure(bg="#caf0f8")
        tk.Label(win, text="Top Players", font=("Impact", 26), bg="#caf0f8", fg="#023e8a").pack(pady=15)
        tree = ttk.Treeview(win, columns=("User", "Coins", "Level", "Best Time"), show="headings")
        for col in ("User", "Coins", "Level", "Best Time"):
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=130)
        tree.pack(pady=20)
        for row in rows:
            tree.insert("", "end", values=row)

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuGame(root)
    root.mainloop()
