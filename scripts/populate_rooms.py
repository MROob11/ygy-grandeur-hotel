import pymysql
from backend.db_config import get_db_connection

HOTEL_DATA = {
    "The Phoenix Hotel": {
        "rooms": [
            {
                "name": "Superior Heritage Room",
                "price": 1450000,
                "desc": "Kamar 25m² dengan sentuhan kolonial klasik, pemandangan kota atau taman. Dilengkapi fasilitas modern dan balkon privat."
            },
            {
                "name": "Deluxe Legacy Room",
                "price": 1750000,
                "desc": "Kamar lebih luas (30m²) dengan desain elegan yang menggabungkan nuansa Eropa dan Jawa. Kamar mandi marmer mewah."
            },
            {
                "name": "Executive Room",
                "price": 2200000,
                "desc": "Akses eksklusif ke Lounge, sarapan gratis, dan cocktail sore. Kamar 35m² dengan kenyamanan premium."
            },
            {
                "name": "Phoenix Suite",
                "price": 3500000,
                "desc": "Suite megah 50m² dengan ruang tamu terpisah, balkon luas, dan pelayanan butler pribadi."
            }
        ]
    },
    "Hyatt Regency Yogyakarta": {
        "rooms": [
            {
                "name": "King Room Garden View",
                "price": 1600000,
                "desc": "Kamar 30m² dengan pemandangan taman tropis yang asri. Balkon privat untuk bersantai menikmati udara segar."
            },
            {
                "name": "Regency Club Room",
                "price": 2300000,
                "desc": "Akses ke Regency Club Lounge dengan sarapan kontinental dan minuman sore. Lantai lebih tinggi dengan view lapangan golf."
            },
            {
                "name": "Regency Suite",
                "price": 3800000,
                "desc": "Suite 60m² dengan ruang tamu dan ruang makan terpisah. Pemandangan spektakuler Gunung Merapi dan lapangan golf."
            }
        ]
    },
    "Royal Ambarrukmo Yogyakarta": {
        "rooms": [
            {
                "name": "Deluxe Room",
                "price": 1800000,
                "desc": "Kamar modern 40m² dengan balkon luas menghadap kota atau Gunung Merapi. Desain interior bernuansa kerajaan Jawa."
            },
            {
                "name": "Premiere Room",
                "price": 2100000,
                "desc": "Kamar lebih luas di lantai atas, menawarkan pemandangan terbaik dan fasilitas lengkap termasuk minibar gratis."
            },
            {
                "name": "Ambarrukmo Suite",
                "price": 4500000,
                "desc": "Kemewahan sejati di ruang 80m², ruang tamu mewah, kamar mandi dengan bathup besar, dan akses lounge eksekutif."
            }
        ]
    },
    "Yogyakarta Marriott Hotel": {
        "rooms": [
            {
                "name": "Deluxe Guest Room",
                "price": 2100000,
                "desc": "Kamar kontemporer 40m² dengan jendela setinggi langit-langit, kasur plushbed Marriott yang terkenal nyaman."
            },
            {
                "name": "M Club Room",
                "price": 2800000,
                "desc": "Akses eksklusif ke M Club Lounge (makan/minum gratis). Terletak di lantai tinggi dengan pemandangan kota Jogja."
            },
            {
                "name": "Junior Suite",
                "price": 3500000,
                "desc": "Suite sudut 60m² dengan ruang duduk terpisah, kamar mandi luas dengan bathup oval, dan akses M Club."
            }
        ]
    },
    "Hotel Tentrem Yogyakarta": {
        "rooms": [
            {
                "name": "Deluxe Room",
                "price": 2300000,
                "desc": "Kamar 40m² yang luas dengan desain modern-Jawa. Sangat populer untuk keluarga dan pebisnis."
            },
            {
                "name": "Premier Room",
                "price": 2700000,
                "desc": "Kamar 50m² dengan sofa bed tambahan dan area kerja yang nyaman. Pilihan tepat untuk kenyamanan ekstra."
            },
            {
                "name": "Executive Suite",
                "price": 5200000,
                "desc": "Suite mewah dilengkapi ruang santai, ruang makan, dan balkon privat. Layanan prioritas VIP check-in."
            }
        ]
    },
    "Mustika Yogyakarta Resort & Spa": {
        "rooms": [
            {
                "name": "Deluxe Garden View",
                "price": 950000,
                "desc": "Kamar bergaya klasik Jawa menghadap taman rimbun. Suasana tenang dan damai, cocok untuk istirahat."
            },
            {
                "name": "Deluxe Volcano View",
                "price": 1200000,
                "desc": "Nikmati pemandangan Gunung Merapi langsung dari balkon kamar Anda. Pengalaman tak terlupakan saat pagi hari."
            },
            {
                "name": "Lagoon Access Room",
                "price": 1800000,
                "desc": "Akses langsung ke kolam renang laguna dari teras kamar Anda. Sangat favorit untuk pasangan dan keluarga."
            }
        ]
    },
    "Plataran Borobudur": {
        "rooms": [
            {
                "name": "Garden Plunge Pool Villa",
                "price": 4500000,
                "desc": "Villa privat dengan kolam renang pribadi kecil (plunge pool) dan taman tropis. Privasi total untuk relaksasi."
            },
            {
                "name": "Borobudur View Villa",
                "price": 6500000,
                "desc": "Villa mewah dengan pemandangan langsung ke Candi Borobudur yang megah. Pengalaman menginap magis dan romantis."
            }
        ]
    },
    "The Manohara Hotel Yogyakarta": {
        "rooms": [
            {
                "name": "Deluxe Room",
                "price": 900000,
                "desc": "Kamar stylish 26m² dengan fasilitas lengkap di pusat kota. Dekat dengan berbagai atraksi wisata."
            },
            {
                "name": "Grand Deluxe Room",
                "price": 1150000,
                "desc": "Kamar sudut yang lebih luas (33m²) dengan pemandangan kota 180 derajat. Interior modern minimalis."
            },
            {
                "name": "Manohara Suite",
                "price": 2500000,
                "desc": "Suite 68m² dengan ruang tamu luas, cocok untuk keluarga atau tamu VIP yang membutuhkan ruang lebih."
            }
        ]
    }
}

def populate_database():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        print("Starting Data Population...")
        
        for hotel_name, data in HOTEL_DATA.items():
            # 1. Find Hotel ID
            print(f"Processing: {hotel_name}")
            cur.execute("SELECT id FROM hotels WHERE name LIKE %s", (f"%{hotel_name}%",))
            hotel = cur.fetchone()
            
            if not hotel:
                print(f"Skipping {hotel_name} (Not found in DB)")
                continue
                
            hotel_id = hotel['id'] # Dictionary access
            
            # 2. Update Hotel Base Price (Set to lowest room price)
            min_price = min(r['price'] for r in data['rooms'])
            cur.execute("UPDATE hotels SET price_per_night = %s WHERE id = %s", (min_price, hotel_id))
            print(f"  - Updated Base Price to: {min_price}")
            
            # 3. Delete existing rooms
            cur.execute("DELETE FROM rooms WHERE hotel_id = %s", (hotel_id,))
            print("  - Cleared old rooms")
            
            # 4. Insert New Rooms
            for room in data['rooms']:
                cur.execute("""
                    INSERT INTO rooms (hotel_id, room_name, price_per_night, description) 
                    VALUES (%s, %s, %s, %s)
                """, (hotel_id, room['name'], room['price'], room['desc']))
                print(f"  - Inserted Room: {room['name']} ({room['price']})")
                
        conn.commit()
        print("\nSUCCESS! Database updated with real room data.")
        
    except Exception as e:
        print(f"\nERROR: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    populate_database()
