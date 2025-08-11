import sqlite3

class Database:
    def __init__(self, db_name="scores.db"):
        self.conn = sqlite3.connect(db_name)
        self.cur = self.conn.cursor()
        self.cur.execute('''CREATE TABLE IF NOT EXISTS scores (
            name TEXT,
            score INTEGER
        )''')
        self.conn.commit()

    def save_score(self, name, score):
        self.cur.execute("SELECT score FROM scores WHERE name = ?", (name,))
        result = self.cur.fetchone()
        if result:
            current_best = result[0]
            if score > current_best:
                self.cur.execute("UPDATE scores SET score = ? WHERE name = ?", (score, name))
        else:
            self.cur.execute("INSERT INTO scores (name, score) VALUES (?, ?)", (name, score))
        self.conn.commit()

    def get_top(self, limit=5):
        self.cur.execute("SELECT name, score FROM scores ORDER BY score DESC LIMIT ?", (limit,))
        return self.cur.fetchall()

    def close(self):
        self.conn.close()
