import pymysql
from backend.db_config import get_db_connection

def reset_ids():
    print("Connecting to database...")
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            print("Deleting all payments...")
            cur.execute("DELETE FROM payments")
            
            print("Resetting payments auto_increment...")
            cur.execute("ALTER TABLE payments AUTO_INCREMENT = 1")
            
            print("Deleting all bookings...")
            cur.execute("DELETE FROM bookings")
            
            print("Resetting bookings auto_increment...")
            cur.execute("ALTER TABLE bookings AUTO_INCREMENT = 1")
            
            conn.commit()
            print("SUCCESS: All bookings and payments cleared. IDs reset to 1.")
            
    except Exception as e:
        conn.rollback()
        print(f"ERROR: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    reset_ids()
