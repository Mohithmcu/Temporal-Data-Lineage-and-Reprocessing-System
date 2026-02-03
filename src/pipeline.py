import sqlite3
import pandas as pd
import os
from datetime import datetime
from transformations import get_transform_function
from router import get_transform_version

DB_PATH = r"c:\Users\Mohith\Downloads\online+retail\chronosplit\db\chronosplit.db"
PROCESSED_DATA_DIR = r"c:\Users\Mohith\Downloads\online+retail\chronosplit\data\processed"

def process_pending_batches():
    print("Checking for pending batches...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Select batches that are NEW or marked for REPROCESS
    cursor.execute("SELECT batch_id, ingestion_time, filename, status FROM batches WHERE status IN ('NEW', 'REPROCESS')")
    pending = cursor.fetchall()
    
    if not pending:
        print("No pending batches found.")
        conn.close()
        return

    print(f"Found {len(pending)} batches to process.")
    
    for row in pending:
        batch_id, ingestion_time, filepath, status = row
        print(f"Processing {batch_id} (Status: {status})...")
        
        # 1. Determine Transform Version
        # Note: In a real system, if it's 'REPROCESS', we might want to force the LATEST version 
        # regardless of ingestion time, or use the router. 
        # The prompt says: "Router decides... if ingestion_time < cutoff: v1 else v2".
        # However, for 'REPROCESS' usually implies we want to apply the NEW logic to old data 
        # IF the logic change was retroactive.
        # BUT the prompt says "Selection based on ingestion time" in step 3. 
        # AND "Selective Reprocessing: When transform changes... identify affected batches... re-run".
        # This implies we might mistakenly processed a batch with v1, but now we want v2?
        # OR we just want to update metadata.
        # Let's assume the Router logic is the single source of truth for "Correct Version for this Batch Time".
        # Wait, if V2 is "New Rule (exclude refunds)", and we apply it based on ingestion time...
        # If we ingest data from 2010 today, it has ingestion_time = Today. So it gets V2.
        # The prompt says "ingestion_time < cutoff" for routing.
        # If we reprocess, we probably want to apply current rules or specific rules.
        # Let's stick to the router using ingestion_time (or maybe content date?)
        # For this demo, let's assume we use the router.
        
        version_id = get_transform_version(ingestion_time)
        print(f"  Selected Transform: {version_id}")
        
        # 2. Load Raw Data
        try:
            df = pd.read_csv(filepath)
            
            # 3. Apply Transform
            transform_func = get_transform_function(version_id)
            processed_df = transform_func(df)
            
            # 4. Save Processed Data
            output_filename = f"processed_{batch_id}_{version_id}.csv"
            output_path = os.path.join(PROCESSED_DATA_DIR, output_filename)
            processed_df.to_csv(output_path, index=False)
            
            # 5. Update Lineage
            # Insert into lineage
            timestamp = datetime.now().isoformat()
            record_count = len(processed_df)
            
            cursor.execute("""
                INSERT INTO lineage (batch_id, transform_version, processed_time, output_path, record_count)
                VALUES (?, ?, ?, ?, ?)
            """, (batch_id, version_id, timestamp, output_path, record_count))
            
            # 6. Update Batch Status
            cursor.execute("UPDATE batches SET status = 'PROCESSED' WHERE batch_id = ?", (batch_id,))
            conn.commit()
            print(f"  Completed {batch_id}. Records: {record_count}")
            
        except Exception as e:
            print(f"  Error processing {batch_id}: {e}")
            cursor.execute("UPDATE batches SET status = 'ERROR' WHERE batch_id = ?", (batch_id,))
            conn.commit()
            
    conn.close()
    print("Processing cycle complete.")

if __name__ == "__main__":
    process_pending_batches()
