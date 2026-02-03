import pandas as pd
import sqlite3
import os
import datetime

# Configuration
SOURCE_FILE = r"c:\Users\Mohith\Downloads\online+retail\Online Retail.xlsx"
RAW_DATA_DIR = r"c:\Users\Mohith\Downloads\online+retail\chronosplit\data\raw"
DB_PATH = r"c:\Users\Mohith\Downloads\online+retail\chronosplit\db\chronosplit.db"

def ingest_data():
    print("Reading source file... (loading first 50000 rows for demo speed)")
    # Using openpyxl engine explicitly as it's an xlsx file
    df = pd.read_excel(SOURCE_FILE, engine='openpyxl', nrows=50000)
    
    print(f"Total rows loaded: {len(df)}")
    
    # Ensure InvoiceDate is datetime
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    
    # Sort by date
    df = df.sort_values('InvoiceDate')
    
    # Group by Month to create manageable batches (Daily might be too many files for a demo, Monthly is good)
    # Actually, the user asked for "Simulated temporal batches". 
    # Let's do Weekly to get enough batches to show progression.
    df['BatchKey'] = df['InvoiceDate'].dt.to_period('W').astype(str).str.replace('/', '_')
    
    unique_batches = df['BatchKey'].unique()
    print(f"Found {len(unique_batches)} batches.")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    for batch_key in unique_batches:
        batch_df = df[df['BatchKey'] == batch_key].copy()
        
        # Drop the helper col
        batch_df = batch_df.drop(columns=['BatchKey'])
        
        # Create unique filename
        filename = f"batch_{batch_key}.csv"
        filepath = os.path.join(RAW_DATA_DIR, filename)
        
        # Save Raw Immutable File
        if not os.path.exists(filepath):
            batch_df.to_csv(filepath, index=False)
            print(f"Saved {filepath}")
        else:
            print(f"Skipping {filepath}, already exists.")
            
        # Metadata Logging
        # We simulate ingestion time as the end of that week + some random offset?
        # Or just current time for "batch_id" creation purposes, but in reality 
        # we want to key them by their content date for this simulation.
        # But wait, "ingestion_time" is when the system SAW it. 
        # For the demo, we can just use the current time or a simulated time.
        # Let's simply log them as 'NEW' status.
        
        # Simulate ingestion happened when the data was generated
        ingestion_time = batch_df['InvoiceDate'].max().isoformat()
        batch_id = f"BATCH-{batch_key}"
        
        try:
            cursor.execute("""
                INSERT INTO batches (batch_id, ingestion_time, filename, status)
                VALUES (?, ?, ?, ?)
            """, (batch_id, ingestion_time, filepath, 'NEW'))
        except sqlite3.IntegrityError:
            print(f"Batch {batch_id} already indexed.")
            
    conn.commit()
    conn.close()
    print("Ingestion complete.")

if __name__ == "__main__":
    ingest_data()
