import sqlite3
from datetime import datetime

def mock_lead_capture(name, email, platform):
    # 1. Connect to (or create) the database file
    conn = sqlite3.connect('autostream_leads.db')
    cursor = conn.cursor()

    # 2. Create the table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            name TEXT,
            email TEXT,
            platform TEXT
        )
    ''')

    # 3. Insert the user data
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT INTO leads (timestamp, name, email, platform)
        VALUES (?, ?, ?, ?)
    ''', (timestamp, name, email, platform))

    # 4. Commit and close
    conn.commit()
    conn.close()
    
    print(f"✅ Lead for {name} saved to SQLite database.")
    return True