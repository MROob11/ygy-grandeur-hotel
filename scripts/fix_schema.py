import pymysql
from backend.db_config import get_db_connection

def fix_schema():
    print("Connecting to database...")
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            print("Altering payment_status to VARCHAR(20)...")
            cur.execute("ALTER TABLE payments MODIFY COLUMN payment_status VARCHAR(20) DEFAULT 'pending'")
            conn.commit()
            print("SUCCESS: Table altered.")
            
    except Exception as e:
        print(f"ERROR: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    fix_schema()
