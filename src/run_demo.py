import os
import subprocess
import time
import sqlite3

SRC_DIR = r"c:\Users\Mohith\Downloads\online+retail\chronosplit\src"
DB_PATH = r"c:\Users\Mohith\Downloads\online+retail\chronosplit\db\chronosplit.db"

def run_script(script_name):
    print(f"\n--- Running {script_name} ---")
    script_path = os.path.join(SRC_DIR, script_name)
    result = subprocess.run(["python", script_path], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr)
    if result.returncode != 0:
        print(f"FAILED: {script_name}")
        return False
    return True

def inspect_lineage(limit=5):
    print(f"\n--- Inspecting Lineage (Top {limit}) ---")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM lineage ORDER BY lineage_id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    print("LineageID | BatchID | Version | Time | Path | Count")
    for r in rows:
        print(r)
    conn.close()

def main():
    print("=== ChronoSplit Demo Start ===")
    
    # 1. Reset DB (Optional, but good for demo)
    print("Initializing Database...")
    run_script("init_db.py")
    
    # 2. Ingest Data
    print("Ingesting Data...")
    if not run_script("ingest.py"):
        print("Ingestion failed. Stopping.")
        return

    # 3. Initial Processing (Should use V1 for old batches, V2 for newer)
    print("Running Pipeline (Initial)...")
    run_script("pipeline.py")
    inspect_lineage()
    
    # 4. Simulate a change: Reprocess EVERYTHING with V2 (or selective)
    # Let's say we found a bug in V1 and want to upgrade all old batches to V2 logic?
    # Or purely selective.
    # We will simply call reprocess.py
    
    print("\n[Simulating Logic Update: Force Reprocess to V2]")
    print("Calling reprocess.py...")
    # modify reprocess.py to accept arg? It currently hardcodes 'v2'.
    # We will just run it.
    run_script("reprocess.py")
    
    inspect_lineage()
    
    print("\n=== Demo Complete ===")

if __name__ == "__main__":
    main()
