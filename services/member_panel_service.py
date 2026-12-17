#functions for the member panel (a member can only see his own data)
import mysql.connector
from database_.db import get_connection
from utils.validations import get_mobile


#view my profile
def view_my_profile(member_id):
    """Show the logged in member's own details."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM members WHERE member_id=%s", (member_id,))
        row = cursor.fetchone()
        if row:
            print(f"ID: {row[0]}, Name: {row[1]}, Mobile: {row[2]}, Email: {row[3]}, Age: {row[4]}, Plan: {row[5]}, Joining Date: {row[6]}")
        else:
            print("Profile not found.")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#view trainers (only name and speciality, no phone or email)
def view_trainers_for_member():
    """Show trainer names and speciality."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT trainer_name, speciality FROM trainers")
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("No trainers found.")
        else:
            for row in rows:
                print(f"Trainer: {row[0]}, Speciality: {row[1]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#view my payments
def view_my_payments(member_id):
    """Show only the logged in member's payments."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT payment_id, paid, paid_by FROM payments WHERE member_id=%s", (member_id,))
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("No payments found.")
        else:
            for row in rows:
                print(f"Payment ID: {row[0]}, Paid: {row[1]}, Paid by: {row[2]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#update my mobile number
def update_my_mobile(member_id):
    """Member can change only his own mobile number."""
    mobile = get_mobile("Enter new mobile number: ")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT member_id FROM members WHERE mobile=%s AND member_id<>%s", (mobile, member_id))
        if cursor.fetchone() is not None:
            print("Another member already uses this mobile number!")
            return

        cursor.execute("UPDATE members SET mobile=%s WHERE member_id=%s", (mobile, member_id))
        conn.commit()
        print("Mobile number updated successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()
