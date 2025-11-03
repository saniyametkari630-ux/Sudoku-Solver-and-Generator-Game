import sqlite3, hashlib, json, time, datetime

DB = "sudoku_game.db"

# -------------------- DATABASE INITIALIZATION --------------------
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        coins INTEGER DEFAULT 0,
        level INTEGER DEFAULT 1,
        best_time REAL
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS puzzles(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        puzzle_data TEXT,
        timestamp TEXT
    )''')
    conn.commit()
    conn.close()

# -------------------- PASSWORD HANDLING --------------------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# -------------------- USER MANAGEMENT --------------------
def register_user(username, password):
    init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, hash_password(password)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def login_user(username, password):
    init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password_hash=?", (username, hash_password(password)))
    user = c.fetchone()
    conn.close()
    return user is not None

# -------------------- PLAYER STATS --------------------
def get_player_stats(username):
    init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT coins, level, best_time FROM users WHERE username=?", (username,))
    data = c.fetchone()
    conn.close()
    if data:
        return {"coins": data[0], "level": data[1], "best_time": data[2]}
    else:
        return {"coins": 0, "level": 1, "best_time": None}

def update_coins(username, delta):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE users SET coins = coins + ? WHERE username=?", (delta, username))
    conn.commit()
    conn.close()

def level_up(username):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE users SET level = level + 1 WHERE username=?", (username,))
    conn.commit()
    conn.close()

def save_best_time(username, elapsed_time):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT best_time FROM users WHERE username=?", (username,))
    best = c.fetchone()
    if best and best[0]:
        if elapsed_time < best[0]:
            c.execute("UPDATE users SET best_time=? WHERE username=?", (elapsed_time, username))
    else:
        c.execute("UPDATE users SET best_time=? WHERE username=?", (elapsed_time, username))
    conn.commit()
    conn.close()

# -------------------- CUSTOM PUZZLES --------------------
def save_custom_puzzle(username, grid):
    init_db()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    data = json.dumps(grid)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO puzzles (username, puzzle_data, timestamp) VALUES (?, ?, ?)", (username, data, timestamp))
    conn.commit()
    conn.close()

def get_user_puzzles(username):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT puzzle_data, timestamp FROM puzzles WHERE username=? ORDER BY timestamp DESC", (username,))
    rows = c.fetchall()
    conn.close()
    return [{"data": json.loads(r[0]), "timestamp": r[1]} for r in rows]

# -------------------- LEADERBOARD --------------------
def get_leaderboard(limit=10):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT username, coins, level, best_time FROM users ORDER BY coins DESC, best_time ASC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    return rows

# -------------------- RESET DATABASE (Optional Dev Tool) --------------------
def reset_database():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS users")
    c.execute("DROP TABLE IF EXISTS puzzles")
    conn.commit()
    conn.close()
    print("✅ Database reset complete.")

# -------------------- AUTO-INIT --------------------
init_db()
