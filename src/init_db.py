import sqlite3
import os

DB_PATH = r"c:\Users\Mohith\Downloads\online+retail\chronosplit\db\chronosplit.db"

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    # Table: batches
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS batches (
        batch_id TEXT PRIMARY KEY,
        ingestion_time DATETIME,
        filename TEXT,
        status TEXT CHECK(status IN ('NEW', 'PROCESSED', 'ERROR', 'REPROCESS'))
    );
    """)
    
    # Table: transforms
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transforms (
        transform_id TEXT PRIMARY KEY,
        start_date DATETIME,
        description TEXT
    );
    """)
    
    # Table: lineage
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lineage (
        lineage_id INTEGER PRIMARY KEY AUTOINCREMENT,
        batch_id TEXT,
        transform_version TEXT,
        processed_time DATETIME,
        output_path TEXT,
        record_count INTEGER,
        FOREIGN KEY(batch_id) REFERENCES batches(batch_id)
    );
    """)
    
    # Seed Data: Transform Versions
    # V1 starts from beginning of time (or distinct past)
    # V2 starts from a cut-off date we will define later (e.g. midway through dataset)
    cursor.execute("INSERT OR IGNORE INTO transforms (transform_id, start_date, description) VALUES (?, ?, ?)",
                   ('v1', '2000-01-01', 'Basic Cleaning'))
    cursor.execute("INSERT OR IGNORE INTO transforms (transform_id, start_date, description) VALUES (?, ?, ?)",
                   ('v2', '2011-09-01', 'Exclude Cancelled Orders')) # Example cutoff
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

if __name__ == "__main__":
    init_db()
