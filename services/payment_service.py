#functions
import mysql.connector
from database_.db import get_connection
from models.payment import payment
from utils.validations import get_int, get_yes_no, get_option, APP_OPTIONS


#add payment
def add_payment():
    """Record whether a member has paid and which app was used."""
    member_id = get_int("Enter member id: ", 1, None, "Member id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # check member exists first
        cursor.execute("SELECT member_name FROM members WHERE member_id=%s", (member_id,))
        row = cursor.fetchone()
        if row is None:
            print("Member not found")
            return

        if get_yes_no("Has " + str(row[0]) + " paid? (y/n): "):
            paid = "Yes"
            paid_by = get_option("Paid by which app (GPay/PhonePe): ", APP_OPTIONS, "app")
        else:
            paid = "No"
            paid_by = "-"

        p = payment(member_id, paid, paid_by)

        query = "INSERT INTO payments (member_id,paid,paid_by) VALUES (%s,%s,%s)"
        values = (p.member_id, p.paid, p.paid_by)

        cursor.execute(query, values)
        conn.commit()
        print("Payment recorded successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#view all payments
def view_payment():
    """Display all payments with member names."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""SELECT payments.payment_id, members.member_name, payments.paid, payments.paid_by
                          FROM payments JOIN members
                          ON members.member_id = payments.member_id""")
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("No payments found.")
        else:
            for row in rows:
                print(f"Payment ID: {row[0]}, Member: {row[1]}, Paid: {row[2]}, Paid by: {row[3]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#search payment
def search_payment():
    """Search payments of a member by member id."""
    member_id = get_int("Enter member id to search: ", 1, None, "Member id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM payments WHERE member_id=%s", (member_id,))
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("No payment found for this member")
        else:
            for row in rows:
                print(f"Payment ID: {row[0]}, Member ID: {row[1]}, Paid: {row[2]}, Paid by: {row[3]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#update payment
def update_payment():
    """Update payment status (for example No -> Yes)."""
    payment_id = get_int("Enter payment id to update: ", 1, None, "Payment id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT payment_id FROM payments WHERE payment_id=%s", (payment_id,))
        if cursor.fetchone() is None:
            print("No payment found with the given ID.")
            return

        if get_yes_no("Has the member paid now? (y/n): "):
            paid = "Yes"
            paid_by = get_option("Paid by which app (GPay/PhonePe): ", APP_OPTIONS, "app")
        else:
            paid = "No"
            paid_by = "-"

        cursor.execute("UPDATE payments SET paid=%s, paid_by=%s WHERE payment_id=%s", (paid, paid_by, payment_id))
        conn.commit()
        print("Payment updated successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#delete payment
def delete_payment():
    """Delete a payment record by ID."""
    payment_id = get_int("Enter payment id to delete: ", 1, None, "Payment id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT payment_id FROM payments WHERE payment_id=%s", (payment_id,))
        if cursor.fetchone() is None:
            print("No payment found with the given ID.")
            return

        if not get_yes_no("Delete this payment record? (y/n): "):
            print("Delete cancelled.")
            return

        cursor.execute("DELETE FROM payments WHERE payment_id=%s", (payment_id,))
        conn.commit()
        print("Payment deleted successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()
