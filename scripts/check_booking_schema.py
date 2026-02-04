import pymysql
from backend.db_config import get_db_connection

def check_booking_schema():
    print("Connecting to database...")
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            print("--- SCHEMA: bookings ---")
            cur.execute("DESCRIBE bookings")
            columns = cur.fetchall()
            for col in columns:
                print(col)
                
            print("\n--- SHOW CREATE TABLE bookings ---")
            cur.execute("SHOW CREATE TABLE bookings")
            create_stmt = cur.fetchone()
            print(create_stmt)
            
    except Exception as e:
        print(f"ERROR: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    check_booking_schema()
