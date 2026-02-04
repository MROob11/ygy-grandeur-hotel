from backend.db_config import get_db_connection

def list_hotels():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, price_per_night FROM hotels")
        hotels = cur.fetchall()
        print("--- HOTEL LIST ---")
        for h in hotels:
            print(f"ID: {h['id']} | Name: {h['name']} | Base Price: {h['price_per_night']}")
            cur.execute("SELECT room_name, price_per_night FROM rooms WHERE hotel_id = %s", (h['id'],))
            rooms = cur.fetchall()
            for r in rooms:
                print(f"   - {r['room_name']}: {r['price_per_night']}")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_hotels()
