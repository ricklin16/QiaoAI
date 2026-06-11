import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect('ai_news.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS news
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 title TEXT NOT NULL,
                 source TEXT,
                 date TEXT,
                 category TEXT)''')
    conn.commit()
    conn.close()

def save_to_db(news_items):
    conn = sqlite3.connect('ai_news.db')
    c = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    
    for item in news_items:
        c.execute("INSERT INTO news (title, date) VALUES (?, ?)", 
                 (item, today))
    
    conn.commit()
    conn.close()
