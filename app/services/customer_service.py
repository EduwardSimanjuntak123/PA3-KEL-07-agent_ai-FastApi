# app/services/customer_service.py
def get_customers(db):
    return db.execute("SELECT * FROM customers").fetchall()