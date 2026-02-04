import requests
import base64
import os

XENDIT_API_KEY = 'xnd_development_pEhopeiAWvFo94wnqXItX4RIyF18SCmL9KLZmE0JKZtD9HFjzRnnruBBfpsm5p'

def create_invoice(external_id, amount, payer_email, description, success_redirect_url=None):
    url = 'https://api.xendit.co/v2/invoices'
    
    auth_string = XENDIT_API_KEY + ':'
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    
    headers = {
        'Authorization': f'Basic {encoded_auth}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'external_id': str(external_id),
        'amount': amount,
        'payer_email': payer_email,
        'description': description,
        'invoice_duration': 86400,
        'currency': 'IDR'
    }
    
    if success_redirect_url:
        data['success_redirect_url'] = success_redirect_url

    try:
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        result = response.json()
        return result['invoice_url']
    except Exception as e:
        print(f"Xendit Error: {e}")
        try:
            print(f"Response: {response.text}")
        except:
            pass
        return None

def get_invoice_url(external_id):
    url = f'https://api.xendit.co/v2/invoices?external_id={external_id}'
    
    auth_string = XENDIT_API_KEY + ':'
    encoded_auth = base64.b64encode(auth_string.encode()).decode()
    headers = {'Authorization': f'Basic {encoded_auth}'}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        invoices = response.json()
        if invoices and len(invoices) > 0:
            return invoices[0]['invoice_url']
        return None
    except Exception as e:
        print(f"Xendit Get Error: {e}")
        return None
