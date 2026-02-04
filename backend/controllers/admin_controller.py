from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app, jsonify
from backend.utils.db import get_db_connection
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import os
from pymysql.cursors import DictCursor

admin_bp = Blueprint('admin', __name__)

def is_admin():
    return 'role' in session and session['role'] == 'admin'

@admin_bp.route('/admin')
def admin_dashboard():
    if not is_admin(): 
        flash('Silakan login terlebih dahulu.', 'warning')
        return redirect(url_for('auth.login'))
    conn = get_db_connection()
    with conn.cursor(DictCursor) as cur:
        cur.execute("""
            SELECT b.*, u.username, h.name as hotel_name, p.proof_filename, p.payment_status, p.amount as paid_amount
            FROM bookings b 
            JOIN users u ON b.user_id = u.id 
            JOIN hotels h ON b.hotel_id = h.id 
            LEFT JOIN payments p ON b.id = p.booking_id 
            ORDER BY b.id DESC
        """)
        all_bookings = cur.fetchall()

        cur.execute("SELECT * FROM hotels ORDER BY id ASC")
        all_hotels = cur.fetchall()
        cur.execute("""
            SELECT r.*, h.name as hotel_name 
            FROM rooms r 
            JOIN hotels h ON r.hotel_id = h.id 
            ORDER BY r.id ASC
        """)
        all_rooms = cur.fetchall()
        
        cur.execute("SELECT * FROM foods ORDER BY id ASC")
        all_foods = cur.fetchall()
        
        cur.execute("""
            SELECT 
                SUM(amount) as total_revenue 
            FROM payments 
            WHERE payment_status = 'success' OR payment_status = 'settlement'
        """)
        total_revenue = cur.fetchone()['total_revenue'] or 0
        
        this_month_row = cur.fetchone()
        monthly_revenue = this_month_row['monthly'] if this_month_row and this_month_row['monthly'] else 0
        
        cur.execute("""
            SELECT SUM(amount) as last_month 
            FROM payments 
            WHERE (payment_status = 'success' OR payment_status = 'settlement') 
            AND MONTH(payment_date) = MONTH(CURRENT_DATE() - INTERVAL 1 MONTH) 
            AND YEAR(payment_date) = YEAR(CURRENT_DATE() - INTERVAL 1 MONTH)
        """)
        last_month_row = cur.fetchone()
        last_month_revenue = last_month_row['last_month'] if last_month_row and last_month_row['last_month'] else 0

        if last_month_revenue > 0:
            growth_percent = ((monthly_revenue - last_month_revenue) / last_month_revenue) * 100
        else:
            growth_percent = 100 if monthly_revenue > 0 else 0

        cur.execute("""
            SELECT 
                DATE_FORMAT(payment_date, '%Y-%m') as month,
                SUM(amount) as total
            FROM payments
            WHERE payment_status = 'success' OR payment_status = 'settlement'
            GROUP BY month
            ORDER BY month DESC
            LIMIT 6
        """)
        chart_data = list(cur.fetchall())
        chart_data.reverse() 
        chart_labels = [row['month'] for row in chart_data]
        chart_values = [float(row['total']) for row in chart_data]

    conn.close()
    
    stats = {
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'growth_percent': round(growth_percent, 1),
        'total_reservations': len(all_bookings),
        'chart_labels': chart_labels,
        'chart_values': chart_values
    }

    return render_template('admin/dashboard.html', bookings=all_bookings, hotels=all_hotels, rooms=all_rooms, foods=all_foods, stats=stats)

@admin_bp.route('/admin/add_hotel', methods=['POST'])
def add_hotel():
    if not is_admin(): return redirect(url_for('auth.login'))
    
    if request.is_json:
        data = request.get_json()
        name = data.get('name')
        price = data.get('price')
        description = data.get('description')
        map_url = data.get('map_url')
        filename = data.get('image_filename')
    else:
        name = request.form['name']
        price = request.form['price']
        description = request.form['description']
        map_url = request.form['map_url']
        file = request.files.get('image')
        filename = None
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], 'hotels', filename))
            
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO hotels (name, price_per_night, description, image_filename, map_url) 
            VALUES (%s, %s, %s, %s, %s)
        """, (name, price, description, filename, map_url))
        conn.commit()
    conn.close()

    if request.is_json:
        return jsonify({"status": "success", "message": "Hotel added"}), 201
    
    flash('Hotel berhasil ditambahkan!')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/delete_hotel/<int:id>')
def delete_hotel(id):
    if not is_admin(): 
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM hotels WHERE id = %s", (id,))
        conn.commit()
    conn.close()
    if request.is_json or request.headers.get('Content-Type') == 'application/json':
        return jsonify({"status": "success", "message": "Hotel deleted"}), 200
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/delete_booking/<int:id>')
def delete_booking(id):
    if not is_admin(): 
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM payments WHERE booking_id = %s", (id,))
        cur.execute("DELETE FROM bookings WHERE id = %s", (id,))
        conn.commit()
    conn.close()
    if request.is_json or request.headers.get('Content-Type') == 'application/json':
        return jsonify({"status": "success", "message": "Booking deleted"}), 200
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/edit_hotel/<int:id>')
def edit_hotel(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    conn = get_db_connection()
    with conn.cursor(DictCursor) as cur:
        cur.execute("SELECT * FROM hotels WHERE id = %s", (id,))
        hotel = cur.fetchone()
    conn.close()
    if not hotel: 
        return redirect(url_for('admin.admin_dashboard'))
    return render_template('admin/edit_hotel.html', hotel=hotel)

@admin_bp.route('/admin/update_hotel/<int:id>', methods=['POST'])
def update_hotel(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    
    if request.is_json:
        data = request.get_json()
        name = data.get('name')
        price = data.get('price')
        description = data.get('description')
        map_url = data.get('map_url')
        filename = data.get('image_filename')
    else:
        name = request.form['name']
        price = request.form['price']
        description = request.form['description']
        map_url = request.form['map_url']
        file = request.files.get('image')
        filename = None
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], 'hotels', filename))
    
    conn = get_db_connection()
    with conn.cursor() as cur:
        if filename:
            cur.execute("""
                UPDATE hotels 
                SET name=%s, price_per_night=%s, description=%s, map_url=%s, image_filename=%s 
                WHERE id=%s
            """, (name, price, description, map_url, filename, id))
        else:
            cur.execute("""
                UPDATE hotels 
                SET name=%s, price_per_night=%s, description=%s, map_url=%s
                WHERE id=%s
            """, (name, price, description, map_url, id))
        conn.commit()
    conn.close()
    
    if request.is_json:
        return jsonify({"status": "success", "message": "Hotel updated"}), 200
        
    flash('Data hotel berhasil diperbarui!')
    return redirect(url_for('admin.admin_dashboard'))

# --- ROOM MANAGEMENT ROUTES ---

@admin_bp.route('/admin/add_room', methods=['POST'])
def add_room():
    if not is_admin(): return redirect(url_for('auth.login'))
    
    hotel_id = request.form['hotel_id']
    name = request.form['name']
    price = request.form.get('price') or 0
    description = request.form.get('description') or ''
    file = request.files.get('image')
    filename = None
    
    file = request.files.get('image')
    filename = None
    
    conn = get_db_connection()
    try:
        if file:
            with conn.cursor() as cur:
                # Get Hotel Name for Folder
                cur.execute("SELECT name FROM hotels WHERE id = %s", (hotel_id,))
                hotel_row = cur.fetchone()
                if hotel_row:
                    hotel_folder = hotel_row['name'].replace(' ', '_')
                    save_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'rooms', hotel_folder)
                    os.makedirs(save_dir, exist_ok=True)
                    
                    filename = secure_filename(file.filename)
                    file.save(os.path.join(save_dir, filename))

        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO rooms (hotel_id, room_name, price_per_night, description, image_filename) 
                VALUES (%s, %s, %s, %s, %s)
            """, (hotel_id, name, price, description, filename))
            conn.commit()
    finally:
        conn.close()
    
    flash('Kamar berhasil ditambahkan!')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/delete_room/<int:id>')
def delete_room(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM rooms WHERE id = %s", (id,))
        conn.commit()
    conn.close()
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/edit_room/<int:id>')
def edit_room(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    conn = get_db_connection()
    with conn.cursor(DictCursor) as cur:
        cur.execute("""
            SELECT r.*, h.name as hotel_name 
            FROM rooms r 
            JOIN hotels h ON r.hotel_id = h.id 
            WHERE r.id = %s
        """, (id,))
        room = cur.fetchone()
        cur.execute("SELECT * FROM hotels")
        hotels = cur.fetchall()
    conn.close()
    return render_template('admin/edit_room.html', room=room, hotels=hotels)

@admin_bp.route('/admin/update_room/<int:id>', methods=['POST'])
def update_room(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    name = request.form['name']
    hotel_id = request.form['hotel_id']
    price = request.form.get('price') or 0
    description = request.form.get('description') or ''
    file = request.files.get('image')
    
    conn = get_db_connection()
    with conn.cursor() as cur:
        if file and file.filename != '':
            # Get Hotel Name for Folder
            cur.execute("SELECT name FROM hotels WHERE id = %s", (hotel_id,))
            hotel_row = cur.fetchone()
            if hotel_row:
                hotel_folder = hotel_row['name'].replace(' ', '_')
                save_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'rooms', hotel_folder)
                os.makedirs(save_dir, exist_ok=True)
                
                filename = secure_filename(file.filename)
                file.save(os.path.join(save_dir, filename))
                
                cur.execute("""
                    UPDATE rooms 
                    SET room_name=%s, hotel_id=%s, price_per_night=%s, description=%s, image_filename=%s 
                    WHERE id=%s
                """, (name, hotel_id, price, description, filename, id))
        else:
            cur.execute("""
                UPDATE rooms 
                SET room_name=%s, hotel_id=%s, price_per_night=%s, description=%s 
                WHERE id=%s
            """, (name, hotel_id, price, description, id))
        conn.commit()
    conn.close()
    flash('Data kamar diperbarui.')
    return redirect(url_for('admin.admin_dashboard'))


@admin_bp.route('/admin/add_food', methods=['POST'])
def add_food():
    if not is_admin(): return redirect(url_for('auth.login'))
    
    if request.is_json:
        data = request.get_json()
        name = data.get('name')
        price = data.get('price')
        description = data.get('description')
        filename = data.get('image_filename')
    else:
        name = request.form['name']
        price = request.form['price']
        description = request.form['description']
        file = request.files.get('image')
        filename = None
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], 'kuliner', filename))
            
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO foods (name, price_range, description, image_filename) 
            VALUES (%s, %s, %s, %s)
        """, (name, price, description, filename))
        conn.commit()
    conn.close()

    if request.is_json:
        return jsonify({"status": "success", "message": "Food added"}), 201
        
    flash('Kuliner berhasil ditambahkan!')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/delete_food/<int:id>')
def delete_food(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM foods WHERE id = %s", (id,))
        conn.commit()
    conn.close()
    if request.is_json:
        return jsonify({"status": "success", "message": "Food deleted"}), 200
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/edit_food/<int:id>')
def edit_food(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    conn = get_db_connection()
    with conn.cursor(DictCursor) as cur:
        cur.execute("SELECT * FROM foods WHERE id = %s", (id,))
        food = cur.fetchone()
    conn.close()
    if not food:
        return redirect(url_for('admin.admin_dashboard'))
    return render_template('admin/edit_food.html', food=food)

@admin_bp.route('/admin/update_food/<int:id>', methods=['POST'])
def update_food(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    
    if request.is_json:
        data = request.get_json()
        name = data.get('name')
        price = data.get('price')
        description = data.get('description')
        filename = data.get('image_filename')
    else:
        name = request.form['name']
        price = request.form['price']
        description = request.form['description']
        file = request.files.get('image')
        filename = None
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], 'kuliner', filename))
            
    conn = get_db_connection()
    with conn.cursor() as cur:
        if filename:
            cur.execute("""
                UPDATE foods SET name=%s, price_range=%s, description=%s, image_filename=%s WHERE id=%s
            """, (name, price, description, filename, id))
        else:
            cur.execute("""
                UPDATE foods SET name=%s, price_range=%s, description=%s WHERE id=%s
            """, (name, price, description, id))
        conn.commit()
    conn.close()

    if request.is_json:
        return jsonify({"status": "success", "message": "Food updated"}), 200
    
    flash('Data kuliner berhasil diperbarui!')
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/approve_booking/<int:id>')
def approve_booking(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE bookings SET status = 'SUCCESS' WHERE id = %s", (id,))
        cur.execute("UPDATE payments SET payment_status = 'success' WHERE booking_id = %s", (id,))
        conn.commit()
    except Exception:
        conn.rollback()
    finally:
        cur.close()
        conn.close()
    if request.is_json:
        return jsonify({"status": "success", "message": "Booking approved"}), 200
    return redirect(url_for('admin.admin_dashboard'))


@admin_bp.route('/admin/profile', methods=['GET', 'POST'])
def admin_profile():
    if not is_admin(): return redirect(url_for('auth.login'))
    
    conn = get_db_connection()
    with conn.cursor(DictCursor) as cur:
        # Get current admin data
        cur.execute("SELECT * FROM users WHERE id = %s", (session['user_id'],))
        user = cur.fetchone()
        
        if request.method == 'POST':
            action = request.form.get('action')
            
            if action == 'update_info':
                new_username = request.form['username']
                new_email = request.form['email']
                try:
                    cur.execute("UPDATE users SET username=%s, email=%s WHERE id=%s", (new_username, new_email, session['user_id']))
                    conn.commit()
                    session['username'] = new_username # Update session
                    flash('Profil berhasil diperbarui!', 'success')
                except Exception as e:
                    flash('Gagal memperbarui profil. Email mungkin sudah digunakan.', 'danger')
                    
            elif action == 'change_password':
                old_pass = request.form['old_password']
                new_pass = request.form['new_password']
                confirm_pass = request.form['confirm_password']
                
                if not check_password_hash(user['password'], old_pass):
                    flash('Password lama salah!', 'danger')
                elif new_pass != confirm_pass:
                    flash('Konfirmasi password tidak cocok!', 'danger')
                else:
                    hashed_pw = generate_password_hash(new_pass)
                    cur.execute("UPDATE users SET password=%s WHERE id=%s", (hashed_pw, session['user_id']))
                    conn.commit()
                    flash('Password berhasil diubah!', 'success')
            
            return redirect(url_for('admin.admin_profile'))
            
    conn.close()
    return render_template('admin/profile.html', user=user)

@admin_bp.route('/admin/approve_cancellation/<int:id>')
def approve_cancellation(id):
    if not is_admin(): return redirect(url_for('auth.login'))
    
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE bookings SET status = 'cancelled' WHERE id = %s", (id,))
        cur.execute("UPDATE payments SET payment_status = 'refunded' WHERE booking_id = %s", (id,))
        
        conn.commit()
    except Exception as e:
        conn.rollback()
        flash(f'Gagal membatalkan: {e}', 'danger')
    finally:
        cur.close()
        conn.close()
        
    flash('Pembatalan disetujui.', 'success')
    return redirect(url_for('admin.admin_dashboard'))
