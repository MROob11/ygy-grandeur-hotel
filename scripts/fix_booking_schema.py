import pymysql
from backend.db_config import get_db_connection

def fix_booking_schema():
    print("Connecting to database...")
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            print("Altering bookings.status to VARCHAR(50) to support 'request_cancel'...")
            cur.execute("ALTER TABLE bookings MODIFY COLUMN status VARCHAR(50) DEFAULT 'pending'")
            conn.commit()
            print("SUCCESS: bookings.status altered to VARCHAR(50).")
            
    except Exception as e:
        print(f"ERROR: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    fix_booking_schema()
