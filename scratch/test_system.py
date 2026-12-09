
import sys
import os
# Set encoding for Windows terminal
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from database.db import init_db
from tools.medical_dataset_tools import build_master_dataset, query_master_dataset

def test_init():
    print("Testing initialization...")
    try:
        init_db()
        print("OK: Database initialized.")
        
        path = build_master_dataset()
        print(f"OK: Medical dataset built at {path}")
        
        # Test with a known symptom from the dataset
        result = query_master_dataset("I have a fever")
        if result:
            print(f"OK: Fast retrieval working: Found {result['disease']}")
        else:
            print("INFO: No fast retrieval match for 'fever'.")
            
        print("\n[SUCCESS] System core logic check passed!")
    except Exception as e:
        print(f"ERROR: System check failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_init()
