#functions
import mysql.connector
from database_.db import get_connection

# staff login details (change these if you want)
STAFF_USERNAME = "admin"
STAFF_PASSWORD = "admin123"


#staff login
def staff_login():
    """Ask staff username and password (3 attempts)."""
    for attempt in range(3):
        username = input("Enter staff username: ").strip()
        password = input("Enter staff password: ").strip()
        if username == STAFF_USERNAME and password == STAFF_PASSWORD:
            print("Login successful! Welcome, staff.")
            return True
        print("Wrong username or password!")
    print("Too many wrong attempts.")
    return False


#member login
def member_login():
    """Member logs in with member id and registered mobile number."""
    member_id_text = input("Enter your member id: ").strip()
    if not member_id_text.isdigit():
        print("Member id must be a number")
        return None
    member_id = int(member_id_text)

    mobile = input("Enter your registered mobile number: ").strip()
    if mobile == "":
        print("Mobile number cannot be empty")
        return None

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT member_name FROM members WHERE member_id=%s AND mobile=%s", (member_id, mobile))
        row = cursor.fetchone()
    except mysql.connector.Error as e:
        print("Database error:", e)
        return None
    finally:
        if conn is not None:
            conn.close()

    if row is None:
        print("Wrong member id or mobile number!")
        return None
    print(f"Login successful! Welcome, {row[0]}.")
    return member_id
