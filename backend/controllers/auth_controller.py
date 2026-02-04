from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from backend.utils.db import get_db_connection
from pymysql.cursors import DictCursor
from datetime import datetime, timedelta
import time

auth_bp = Blueprint('auth', __name__)

login_attempts = {}

def check_rate_limit(ip):
    now = time.time()
    if ip in login_attempts:
        attempts, last_attempt = login_attempts[ip]
        if now - last_attempt < 300:
            if attempts >= 5:
                return False
        else:
            login_attempts[ip] = (1, now)
    else:
        login_attempts[ip] = (1, now)
    return True

def record_failed_attempt(ip):
    now = time.time()
    if ip in login_attempts:
        attempts, _ = login_attempts[ip]
        login_attempts[ip] = (attempts + 1, now)
    else:
        login_attempts[ip] = (1, now)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        client_ip = request.remote_addr
        
        if not check_rate_limit(client_ip):
            flash('Terlalu banyak percobaan login. Coba lagi dalam 5 menit.', 'danger')
            return render_template('auth/login.html'), 429
        
        if request.is_json:
            data = request.get_json()
            email = data.get('email')
            password = data.get('password')
        else:
            email = request.form.get('email')
            password = request.form.get('password')
        conn = get_db_connection()
        with conn.cursor(DictCursor) as cur:
            cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            if client_ip in login_attempts:
                del login_attempts[client_ip]
            
            session['user_id'] = user['id']
            session['role'] = user['role']
            session['username'] = user['username']
            session.permanent = True

            if request.is_json:
                return {"status": "success", "message": "Login Berhasil!", "user": user['username']}, 200

            if user['role'] == 'admin':
                return redirect(url_for('admin.admin_dashboard'))
            return redirect(url_for('user.profile'))
        else:
            record_failed_attempt(client_ip)
            flash('Email atau password salah!', 'danger')
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if request.is_json:
            data = request.get_json()
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
        else:
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
    
        hashed_password = generate_password_hash(password)
        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO users (username, email, password, role) VALUES (%s, %s, %s, 'user')", 
                            (username, email, hashed_password))
                conn.commit()
            if request.is_json:
                return {"status": "success", "message": "Registrasi Berhasil!"}, 201
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('auth.login'))
        except Exception:
            flash('Email sudah terdaftar!', 'danger')
            return redirect(url_for('auth.register'))
        finally:
            conn.close()
    return render_template('auth/register.html')


@auth_bp.route('/change_password', methods=['GET', 'POST'])
def change_password():
    if 'user_id' not in session: 
        if request.is_json:
            return {"status": "error", "message": "Unauthorized"}, 401
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        if request.is_json:
            data = request.get_json()
            old_pw = data.get('old_password')
            new_pw = data.get('new_password')
        else:
            old_pw = request.form.get('old_password')
            new_pw = request.form.get('new_password')
        
        conn = get_db_connection()
        cur = conn.cursor(DictCursor)
        cur.execute("SELECT password FROM users WHERE id = %s", (session['user_id'],))
        user = cur.fetchone()
        
        if user and check_password_hash(user['password'], old_pw):
            hashed_pw = generate_password_hash(new_pw)
            cur.execute("UPDATE users SET password = %s WHERE id = %s", (hashed_pw, session['user_id']))
            conn.commit()
            cur.close()
            conn.close()
            
            if request.is_json:
                return {"status": "success", "message": "Password updated"}, 200
            
            flash('Password berhasil diperbarui!', 'success')
            return redirect(url_for('user.profile'))
        else:
            cur.close()
            conn.close()
            if request.is_json:
                return {"status": "error", "message": "Password lama salah"}, 400
            flash('Password lama salah!', 'danger')
            return redirect(url_for('auth.change_password'))

    return render_template('auth/change_password.html')

@auth_bp.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        step = request.form.get('step', '1')
        
        if step == '1':
            email = request.form.get('email')
            conn = get_db_connection()
            with conn.cursor(DictCursor) as cur:
                cur.execute("SELECT id, username FROM users WHERE email = %s", (email,))
                user = cur.fetchone()
            conn.close()
            
            if user:
                session['reset_email'] = email
                session['reset_user_id'] = user['id']
                flash('Email ditemukan. Silakan masukkan password baru.', 'info')
                return render_template('auth/forgot_password.html', step=2, email=email)
            else:
                flash('Email tidak terdaftar di sistem.', 'danger')
                return render_template('auth/forgot_password.html', step=1)
        
        elif step == '2':
            if 'reset_email' not in session:
                flash('Sesi reset telah habis. Silakan mulai dari awal.', 'warning')
                return redirect(url_for('auth.forgot_password'))
            
            email_confirm = request.form.get('email_confirm')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            if email_confirm != session.get('reset_email'):
                flash('Email tidak cocok!', 'danger')
                return render_template('auth/forgot_password.html', step=2, email=session.get('reset_email'))
            
            if new_password != confirm_password:
                flash('Password tidak cocok!', 'danger')
                return render_template('auth/forgot_password.html', step=2, email=session.get('reset_email'))
            
            if len(new_password) < 6:
                flash('Password minimal 6 karakter!', 'danger')
                return render_template('auth/forgot_password.html', step=2, email=session.get('reset_email'))
            
            hashed_pw = generate_password_hash(new_password)
            conn = get_db_connection()
            with conn.cursor() as cur:
                cur.execute("UPDATE users SET password = %s WHERE id = %s", 
                           (hashed_pw, session['reset_user_id']))
                conn.commit()
            conn.close()
            
            session.pop('reset_email', None)
            session.pop('reset_user_id', None)
            
            flash('Password berhasil direset! Silakan login dengan password baru.', 'success')
            return redirect(url_for('auth.login'))
    
    return render_template('auth/forgot_password.html', step=1)

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('user.home'))
