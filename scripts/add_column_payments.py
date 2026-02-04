import pymysql
from backend.db_config import get_db_connection

def add_external_id_column():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            print("Memeriksa kolom 'external_id' di tabel 'payments'...")
            cur.execute("SHOW COLUMNS FROM payments LIKE 'external_id'")
            result = cur.fetchone()
            
            if not result:
                print("Kolom tidak ditemukan. Menambahkan kolom 'external_id'...")
                cur.execute("ALTER TABLE payments ADD COLUMN external_id VARCHAR(100) AFTER method")
                conn.commit()
                print("Berhasil menambahkan kolom 'external_id'.")
            else:
                print("Kolom 'external_id' sudah ada.")
                
    except Exception as e:
        print(f"Terjadi kesalahan: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_external_id_column()
