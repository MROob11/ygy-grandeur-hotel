from backend.db_config import get_db_connection

def add_proof_column():
    print("Migrating DB: Adding proof_filename column...")
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SHOW COLUMNS FROM payments LIKE 'proof_filename'")
            if not cur.fetchone():
                cur.execute("ALTER TABLE payments ADD COLUMN proof_filename VARCHAR(255) AFTER payment_status")
                conn.commit()
                print("Column 'proof_filename' added successfully.")
            else:
                print("Column 'proof_filename' already exists.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    add_proof_column()
