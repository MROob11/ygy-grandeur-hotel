from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app, jsonify
from backend.utils.db import get_db_connection
from datetime import datetime
from werkzeug.utils import secure_filename
from pymysql.cursors import DictCursor
import os
from backend.services.pricing_service import calculate_dynamic_price, HOLIDAYS

from backend.services.payment_service import create_xendit_invoice, check_transaction_status

user_bp = Blueprint('user', __name__)



@user_bp.route('/')
def home():
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM hotels LIMIT 3")
        hotels = cur.fetchall()
        cur.execute("SELECT * FROM foods LIMIT 3")
        foods = cur.fetchall()
        cur.execute("SELECT author, content, rating, image_filename FROM reviews ORDER BY id DESC LIMIT 4")
        reviews = cur.fetchall()
    conn.close()
    if request.is_json:
        return jsonify({"hotels": hotels, "foods": foods, "reviews": reviews})
    return render_template('user/index.html', hotels=hotels, foods=foods, reviews=reviews)

@user_bp.route('/collection')
def collection():
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM hotels")
        hotels = cur.fetchall()
        cur.execute("SELECT * FROM foods")
        foods = cur.fetchall()
        cur.execute("SELECT * FROM reviews ORDER BY id DESC")
        reviews = cur.fetchall()
    conn.close()
    return render_template('user/koleksi.html', hotels=hotels, foods=foods, reviews=reviews)

@user_bp.route('/submit_review', methods=['POST'])
def submit_review():
    if request.is_json:
        data = request.get_json()
        nama = data.get('nama')
        rating = data.get('rating')
        ulasan = data.get('ulasan')
        filename = data.get('image_filename')
    else:
        nama = request.form.get('nama')
        rating = request.form.get('rating')
        ulasan = request.form.get('ulasan')
        file = request.files.get('review_image')
        filename = None
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
            filename = timestamp + filename
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
    
    if nama and rating and ulasan:
        conn = get_db_connection()
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO reviews (author, content, rating, image_filename) 
                VALUES (%s, %s, %s, %s)
            """, (nama, ulasan, rating, filename))
            conn.commit()
        conn.close()
        if request.is_json:
            return jsonify({"status": "success", "message": "Review submitted"}), 201
        flash('Terima kasih! Ulasan dan foto Anda telah diterbitkan.')
    else:
        if request.is_json:
            return jsonify({"status": "error", "message": "Incomplete data"}), 400
        flash('Mohon lengkapi data ulasan.')
        
    return redirect(url_for('user.home'))

@user_bp.route('/koleksi')
def koleksi():
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM hotels")
        hotels = cur.fetchall()
    conn.close()
    return render_template('user/koleksi.html', hotels=hotels)

@user_bp.route('/kuliner')
def kuliner():
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM foods")
        foods = cur.fetchall()
    conn.close()
    return render_template('user/kuliner.html', foods=foods)

@user_bp.route('/booking/<int:hotel_id>', methods=['GET', 'POST'])
def booking(hotel_id):
    if 'user_id' not in session:
        if request.is_json:
            return jsonify({"status": "error", "message": "Unauthorized"}), 401
        return redirect(url_for('auth.login'))
        
    conn = get_db_connection()
    
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM hotels WHERE id = %s", (hotel_id,))
        hotel = cur.fetchone()
        cur.execute("SELECT * FROM rooms WHERE hotel_id = %s", (hotel_id,))
        rooms = cur.fetchall()

    if request.method == 'POST':
        if request.is_json:
            data = request.get_json()
            room_id = data.get('room_id')
            check_in_str = data.get('check_in')
            check_out_str = data.get('check_out')
        else:
            room_id = request.form.get('room_id')
            check_in_str = request.form.get('check_in')
            check_out_str = request.form.get('check_out')
        
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT price_per_night, room_name FROM rooms WHERE id = %s", (room_id,))
                room = cur.fetchone()
                
                pricing_result = calculate_dynamic_price(check_in_str, check_out_str, room['price_per_night'])
                if not pricing_result:
                    raise ValueError("Tanggal tidak valid")
                
                total_price = pricing_result['total_price']
                

                cur.execute("""
                    INSERT INTO bookings (user_id, hotel_id, room_id, check_in, check_out, total_price, status) 
                    VALUES (%s, %s, %s, %s, %s, %s, 'pending')
                """, (session['user_id'], hotel_id, room_id, check_in_str, check_out_str, total_price))
                
                booking_id = cur.lastrowid 
                
                cur.execute("SELECT full_name, email FROM users WHERE id = %s", (session['user_id'],))
                user_info = cur.fetchone()
                
                description = f"Hotel {hotel['name']} - Room {room['room_name']}"
                
                link_balik = url_for('user.profile', _external=True)

                invoice_url = create_xendit_invoice(
                    booking_id=booking_id,
                    amount=int(total_price),
                    customer_email=user_info['email'],
                    description=description,
                    success_redirect_url=link_balik  
                )

                if invoice_url:
                    cur.execute("""
                        INSERT INTO payments (booking_id, method, amount, payment_status, payment_date, external_id) 
                        VALUES (%s, %s, %s, %s, NOW(), %s)
                    """, (booking_id, 'xendit_invoice', total_price, 'pending', str(booking_id)))
                    
                    conn.commit()
                    
                    return jsonify({'redirect_url': invoice_url}), 200

                else: 
                    conn.rollback()
                    return jsonify({"status": "error", "message": "Gagal membuat invoice Xendit"}), 500

        except Exception as e:
            conn.rollback()
            print(f"Booking Error: {e}")
            if request.is_json:
                return jsonify({"status": "error", "message": str(e)}), 500
            flash('Terjadi kesalahan saat menyimpan pesanan.')
            return redirect(url_for('user.booking', hotel_id=hotel_id))
        finally:
            conn.close()
            
    return render_template('user/booking.html', hotel=hotel, rooms=rooms, holidays=HOLIDAYS)

@user_bp.route('/booking/detail/<int:booking_id>')
def booking_detail(booking_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("""
            SELECT b.*, h.name as hotel_name, h.image_filename as hotel_image, h.map_url,
                   r.room_name, r.description as room_desc,
                   p.method as payment_method, p.amount as total_amount, p.payment_status
            FROM bookings b
            JOIN hotels h ON b.hotel_id = h.id
            JOIN rooms r ON b.room_id = r.id
            LEFT JOIN payments p ON b.id = p.booking_id
            WHERE b.id = %s AND b.user_id = %s
        """, (booking_id, session['user_id']))
        detail = cur.fetchone()
    conn.close()
    if not detail:
        if request.is_json: return jsonify({"status": "error", "message": "Not found"}), 404
        flash("Detail pesanan tidak ditemukan.")
        return redirect(url_for('user.profile'))
    if request.is_json: return jsonify(detail)
    return render_template('user/booking_detail.html', d=detail)

@user_bp.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    conn = get_db_connection()
    cur = conn.cursor(DictCursor)
    
    cur.execute("""
        SELECT b.id as booking_id
        FROM bookings b
        WHERE b.user_id = %s AND b.status = 'pending'
    """, (session['user_id'],))
    pending_bookings = cur.fetchall()
    
    for item in pending_bookings:
        bid = item['booking_id']
        
        xendit_status = check_transaction_status(bid)
        
        if xendit_status:
            print(f"[DEBUG] Booking {bid} Status Xendit: {xendit_status}")
            
            new_db_status = 'pending'
            if xendit_status == 'SETTLED' or xendit_status == 'PAID':
                new_db_status = 'SUCCESS'
            elif xendit_status == 'EXPIRED':
                new_db_status = 'cancelled'
            
            if new_db_status != 'pending':
                cur.execute("UPDATE bookings SET status=%s WHERE id=%s", (new_db_status, bid))
                
                pay_status = 'success' if new_db_status == 'SUCCESS' else 'failed'
                cur.execute("UPDATE payments SET payment_status=%s WHERE booking_id=%s", (pay_status, bid))
                conn.commit()

    cur.execute("SELECT * FROM users WHERE id = %s", (session['user_id'],))
    user_data = cur.fetchone()
    cur.execute("""
        SELECT b.id, b.check_in, b.check_out, b.status as booking_status,
               h.name as hotel_name, p.method as payment_method, 
               p.amount as total_amount, p.payment_status  
        FROM bookings b
        JOIN hotels h ON b.hotel_id = h.id
        LEFT JOIN payments p ON b.id = p.booking_id
        WHERE b.user_id = %s
        ORDER BY b.id DESC
    """, (session['user_id'],))
    bookings = cur.fetchall()
    
    cur.close()
    conn.close()
    if request.is_json: return jsonify({"user": user_data, "bookings": bookings})
    return render_template('user/profile.html', bookings=bookings, user=user_data)

@user_bp.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' not in session: 
        if request.is_json: return jsonify({"status": "error"}), 401
        return redirect(url_for('auth.login'))
    conn = get_db_connection()
    cur = conn.cursor(DictCursor)
    if request.method == 'POST':
        if request.is_json:
            data = request.get_json()
            full_name = data.get('full_name')
            email = data.get('email')
            phone = data.get('phone')
            address = data.get('address')
        else:
            full_name = request.form.get('full_name')
            email = request.form.get('email')
            phone = request.form.get('phone')
            address = request.form.get('address')
        cur.execute("UPDATE users SET full_name=%s, email=%s, phone=%s, address=%s WHERE id=%s", 
                    (full_name, email, phone, address, session['user_id']))
        conn.commit()
        if request.is_json: return jsonify({"status": "success"}), 200
        flash('Profil berhasil diperbarui!', 'success')
        return redirect(url_for('user.profile'))
    cur.execute("SELECT * FROM users WHERE id = %s", (session['user_id'],))
    user_data = cur.fetchone()
    cur.close()
    conn.close()
    return render_template('user/edit_profile.html', user=user_data)

@user_bp.route('/booking/upload_proof/<int:booking_id>', methods=['POST'])
def upload_proof(booking_id):
    if 'user_id' not in session:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    
    if 'proof' not in request.files:
        return jsonify({"status": "error", "message": "No file part"}), 400
        
    file = request.files['proof']
    
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400
        
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

    if file and allowed_file(file.filename):
        filename = secure_filename(f"proof_{booking_id}_{int(datetime.now().timestamp())}_{file.filename}")
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) 
        upload_folder = os.path.join(base_dir, 'static', 'uploads', 'proofs')
        
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder, exist_ok=True)
            
        full_path = os.path.join(upload_folder, filename)
        file.save(full_path)
        
        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                check_sql = "SELECT id FROM payments WHERE booking_id = %s"
                cur.execute(check_sql, (booking_id,))
                existing_payment = cur.fetchone()
                
                if not existing_payment:
                    insert_sql = """
                        INSERT INTO payments (booking_id, method, amount, payment_status, proof_filename, payment_date)
                        SELECT id, 'manual_transfer', total_price, 'pending', %s, NOW()
                        FROM bookings WHERE id=%s
                    """
                    cur.execute(insert_sql, (filename, booking_id))
                else:
                    update_sql = "UPDATE payments SET proof_filename=%s WHERE booking_id=%s"
                    cur.execute(update_sql, (filename, booking_id))
                
                conn.commit()
                flash('Bukti pembayaran berhasil diupload! Menunggu verifikasi admin.', 'success')
                return jsonify({"status": "success"}), 200
        except Exception as e:
            conn.rollback()
            return jsonify({"status": "error", "message": f"Database error details: {str(e)}"}), 500
        finally:
            conn.close()

    else:
        return jsonify({"status": "error", "message": "Format file tidak diizinkan."}), 400

@user_bp.route('/booking/cancel/<int:id>', methods=['POST'])
def cancel_booking(id):
    if 'user_id' not in session:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT status FROM bookings WHERE id = %s AND user_id = %s", (id, session['user_id']))
            booking = cur.fetchone()
            
            if not booking:
                return jsonify({"status": "error", "message": "Booking not found"}), 404
            
            status = booking['status']
            new_status = None
            
            if status == 'pending':
                new_status = 'cancelled'
                cur.execute("UPDATE bookings SET status = %s WHERE id = %s", (new_status, id))
                cur.execute("UPDATE payments SET payment_status = 'failed' WHERE booking_id = %s", (id,))
                msg = "Pesanan berhasil dibatalkan."
                
            elif status == 'SUCCESS' or status == 'confirmed':
                new_status = 'request_cancel'
                cur.execute("UPDATE bookings SET status = %s WHERE id = %s", (new_status, id))
                msg = "Permintaan pembatalan dikirim. Menunggu konfirmasi admin."
                
            else:
                return jsonify({"status": "error", "message": "Tidak dapat membatalkan pesanan ini."}), 400
            
            conn.commit()
            
            if request.is_json:
                return jsonify({"status": "success", "message": msg, "new_status": new_status}), 200
            
            flash(msg, 'success')
            return redirect(url_for('user.booking_detail', booking_id=id))

    except Exception as e:
        conn.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        conn.close()

@user_bp.route('/booking/pay/<int:booking_id>')
def pay_booking_xendit(booking_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT total_price, status FROM bookings WHERE id = %s", (booking_id,))
            booking = cur.fetchone()
            
            if not booking:
                flash("Pesanan tidak ditemukan.", "danger")
                return redirect(url_for('user.profile'))
            
            if booking['status'] == 'SUCCESS':
                flash("Pesanan sudah dibayar.", "info")
                return redirect(url_for('user.profile'))

            cur.execute("SELECT email FROM users WHERE id = %s", (session['user_id'],))
            user_email = cur.fetchone()['email']
            
            invoice_url = create_xendit_invoice(
                booking_id=booking_id,
                amount=int(booking['total_price']),
                customer_email=user_email,
                description=f"Re-payment Booking #{booking_id}"
            )
            
            if invoice_url:
                return redirect(invoice_url)
            else:
                flash("Gagal membuat link pembayaran.", "danger")
                return redirect(url_for('user.profile'))
    except Exception as e:
        print(f"Error pay_booking: {e}")
        flash("Terjadi kesalahan sistem.", "danger")
        return redirect(url_for('user.profile'))
    finally:
        conn.close()


