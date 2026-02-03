from datetime import datetime

# Define cutoff dates for transformations
# in a real system, these might come from a DB or config file
# V2 starts from 2011-09-01 based on our previous init_db decision
V2_START_DATE = datetime(2011, 9, 1)

def get_transform_version(ingestion_time_str):
    """
    Decides which transform version to apply based on ingestion timestamp.
    """
    if not ingestion_time_str:
        return 'v1'
        
    # Parse ingestion time. 
    # The format stored in DB is isoformat: YYYY-MM-DDTHH:MM:SS.mmmmmm
    try:
        ingestion_dt = datetime.fromisoformat(ingestion_time_str)
    except ValueError:
        # Fallback if format is different
        return 'v1'
        
    if ingestion_dt >= V2_START_DATE:
        return 'v2'
    else:
        return 'v1'
