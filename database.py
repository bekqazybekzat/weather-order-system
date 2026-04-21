import sqlite3

conn = sqlite3.connect('weather_orders.db')
cursor = conn.cursor()

print("ALL USERS")
cursor.execute("SELECT * FROM users")
for row in cursor.fetchall():
    print(row)

print("\nALL ORDERS")
cursor.execute("SELECT * FROM orders")
for row in cursor.fetchall():
    print(row)

conn.close()