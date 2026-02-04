import os

# JANGAN PERNAH HARDCODE API KEY DI SINI UTK PRODUCTION!
# Load dari Environment Variable
XENDIT_SECRET_KEY = os.environ.get('XENDIT_SECRET_KEY')

def get_xendit_headers():
    if not XENDIT_SECRET_KEY:
        raise ValueError("XENDIT_SECRET_KEY belum diset. Pastikan file .env sudah dibuat dan diload!")
        
    api_key_bytes = (XENDIT_SECRET_KEY + ':').encode('ascii')
    base64_api_key = base64.b64encode(api_key_bytes).decode('ascii')
    return {
        'Authorization': f'Basic {base64_api_key}',
        'Content-Type': 'application/json'
    }

def create_xendit_invoice(booking_id, amount, customer_email=None, description="Booking Hotel YGY", success_redirect_url=None):
    try:
        headers = get_xendit_headers() 

        payload = {
            'external_id': str(booking_id),
            'amount': int(amount),
            'description': description,
            'invoice_duration': 86400,
            'currency': 'IDR',
            'reminder_time': 1
        }
        
        if success_redirect_url:
            payload['success_redirect_url'] = success_redirect_url
            payload['failure_redirect_url'] = success_redirect_url

        if customer_email:
            payload['payer_email'] = customer_email

        response = requests.post(
            'https://api.xendit.co/v2/invoices', 
            headers=headers, 
            json=payload
        )
        
        data = response.json()
        
        if response.status_code == 200:
            return data['invoice_url']
        else:
            print(f"Xendit Error: {data}")
            return None

    except Exception as e:
        print(f"System Error di Payment Service: {e}")
        return None

def check_transaction_status(booking_id):
    try:
        headers = get_xendit_headers()
        
        response = requests.get(
            f'https://api.xendit.co/v2/invoices?external_id={booking_id}',
            headers=headers
        )
        
        data = response.json()
        
        if response.status_code == 200 and len(data) > 0:
            return data[0]['status']
        return None
        
    except Exception as e:
        print(f"Check Status Error: {e}")
        return None
