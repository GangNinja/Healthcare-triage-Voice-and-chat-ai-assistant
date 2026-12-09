import sqlite3

def check_sales_db():
    conn = sqlite3.connect(r'e:\health_voice_agent\disease_call\data\sales_crm.db')
    cursor = conn.cursor()
    
    print("Tables in sales_crm.db:")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    for table in tables:
        print(f" - {table[0]}")
        
    print("\nSearching for 'malaria' in sales_crm.db:")
    for table in tables:
        table_name = table[0]
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [c[1] for c in cursor.fetchall()]
        for col in columns:
            query = f"SELECT COUNT(*) FROM {table_name} WHERE {col} LIKE '%malaria%'"
            try:
                cursor.execute(query)
                count = cursor.fetchone()[0]
                if count > 0:
                    print(f" FOUND {count} matches in {table_name}.{col}")
            except Exception as e:
                pass

if __name__ == "__main__":
    check_sales_db()
