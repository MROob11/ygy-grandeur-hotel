import pymysql
from backend.db_config import get_db_connection

def fix_database():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            print("Altering table 'payments', column 'method' to VARCHAR(50)...")
            cur.execute("ALTER TABLE payments MODIFY COLUMN method VARCHAR(50)")
            conn.commit()
            print("Database fixed successfully.")
    except Exception as e:
        print(f"Error fixing database: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    fix_database()
