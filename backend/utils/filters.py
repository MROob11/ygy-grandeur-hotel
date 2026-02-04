def zfill_filter(s, width):
    return str(s).zfill(width)

def format_id_filter(booking_id, check_in_date):
    date_str = str(check_in_date).replace('-', '') 
    return f"TJ/{date_str}/{str(booking_id).zfill(3)}"