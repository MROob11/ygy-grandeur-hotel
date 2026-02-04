from datetime import datetime, timedelta

HOLIDAY_SURCHARGE_PERCENT = 0.50  # +50% untuk hari libur
DAILY_DISCOUNT_PERCENT = 0.05     # -5% diskon harian

HOLIDAYS = [
    "2026-01-25", 
    "2026-02-14", 
    "2026-01-18", 
    "2026-01-01", 
]

def is_holiday(date_obj):
    date_str = date_obj.strftime("%Y-%m-%d")
    if date_str in HOLIDAYS:
        return True
    if date_obj.weekday() == 6:
        return True
    return False

def calculate_dynamic_price(check_in_str, check_out_str, base_price_per_night):
    try:
        d1 = datetime.strptime(check_in_str, "%Y-%m-%d")
        d2 = datetime.strptime(check_out_str, "%Y-%m-%d")
    except ValueError:
        return None

    days = (d2 - d1).days
    if days < 1:
        days = 1 

    total_price = 0
    breakdown = []
    
    current_date = d1
    for _ in range(days):
        day_price = float(base_price_per_night)
        note = "Normal"
        
        if is_holiday(current_date):
            surcharge = day_price * HOLIDAY_SURCHARGE_PERCENT
            day_price += surcharge
            note = "Holiday/Weekend (+50%)"
        
        discount = day_price * DAILY_DISCOUNT_PERCENT
        day_price -= discount
        note += ", Discount (-5%)"

        total_price += day_price
        
        breakdown.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "original_price": float(base_price_per_night),
            "final_price": day_price,
            "note": note
        })
        
        current_date += timedelta(days=1)
        
    return {
        "total_price": total_price,
        "breakdown": breakdown,
        "base_price": float(base_price_per_night),
        "days": days
    }
