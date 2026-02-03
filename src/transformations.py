import pandas as pd

def transform_v1(df):
    """
    Version 1: Basic Cleaning
    - Drop rows with missing CustomerID
    - Standardize Country names (e.g. RSA -> South Africa) if needed (optional implementation)
    - Ensure InvoiceDate is datetime
    """
    # Copy to avoid SettingWithCopy warnings on the original df if passed
    df = df.copy()
    
    # 1. Drop missing CustomerID
    initial_count = len(df)
    df = df.dropna(subset=['CustomerID'])
    
    # 2. Convert types
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['CustomerID'] = df['CustomerID'].astype(int)
    
    # 3. Simple column selection/renaming if we wanted standard schema
    # We'll just keep all columns for now but ensure consistency
    
    return df

def transform_v2(df):
    """
    Version 2: New Rule - Exclude Cancelled Orders
    - Inherits all V1 cleaning
    - Adds rule: Remove rows where InvoiceNo starts with 'C'
    """
    # Apply V1 first
    df = transform_v1(df)
    
    # New Rule: Exclude Cancelled
    # Cancelled orders have InvoiceNo starting with 'C'
    df = df[~df['InvoiceNo'].astype(str).str.startswith('C')]
    
    return df

def get_transform_function(version_id):
    if version_id == 'v1':
        return transform_v1
    elif version_id == 'v2':
        return transform_v2
    else:
        raise ValueError(f"Unknown transform version: {version_id}")
