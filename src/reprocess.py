import sqlite3
import pipeline

DB_PATH = r"c:\Users\Mohith\Downloads\online+retail\chronosplit\db\chronosplit.db"

def trigger_reprocessing(target_transform_version):
    """
    Identifies batches that need to be reprocessed based on a logic change.
    For this demo, we assume we want to re-run batches that were processed with an OLDER version,
    OR just specific batches if we had a bug.
    
    Scenario: We deployed V2 (filtering cancellations). 
    We realize we want to apply this to ALL data, or just data from a certain period.
    
    The Prompt says: "Selective Reprocessing... identify affected batches, re-run only those".
    
    Let's say we want to apply V2 to batches that were previously processed with V1,
    IF they fall under the new V2 era (maybe we fixed a bug in the router or transform).
    
    OR, valid case: We changed the definition of "Clean". We want to re-process EVERYTHING with V2.
    """
    print(f"Triggering reprocessing for target version: {target_transform_version}")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Simple logic: Find all batches. Mark them as REPROCESS. 
    # In a real app, we would query lineage to see which ones used 'v1' and update them.
    
    print("Identifying affected batches...")
    cursor.execute("SELECT batch_id FROM lineage WHERE transform_version != ?", (target_transform_version,))
    affected_batches = cursor.fetchall()
    
    if not affected_batches:
        print("No batches found with different version.")
        conn.close()
        return

    count = 0
    for (batch_id,) in affected_batches:
        # Check if we should actually update this. 
        # For simplicity, let's mark all non-matching versions for re-process.
        # This mimics "Migrating historical data to V2 schema".
        cursor.execute("UPDATE batches SET status = 'REPROCESS' WHERE batch_id = ?", (batch_id,))
        count += 1
        
    conn.commit()
    conn.close()
    
    print(f"Marked {count} batches for reprocessing.")
    
    # Trigger the pipeline
    pipeline.process_pending_batches()

if __name__ == "__main__":
    # Test: Upgrade everything to v2
    trigger_reprocessing('v2')
