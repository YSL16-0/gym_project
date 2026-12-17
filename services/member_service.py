#functions
import mysql.connector
from database_.db import get_connection
from models.member import member
from utils.validations import (get_name, get_mobile, get_email, get_age, get_date,
                               get_option, get_int, get_yes_no, get_search, PLAN_OPTIONS)


#add member
def add_member():
    """Add a new member to the database."""
    member_name = get_name("Enter member name: ")
    mobile = get_mobile("Enter mobile number: ")
    email = get_email("Enter email: ")
    age = get_age("Enter age (13 or above): ")
    plan = get_option("Enter plan (Monthly/Quarterly/Yearly): ", PLAN_OPTIONS, "plan")
    joining_date = get_date("Enter joining date (YYYY-MM-DD): ")

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # mobile number must be unique (members also use it to log in)
        cursor.execute("SELECT member_id FROM members WHERE mobile=%s", (mobile,))
        if cursor.fetchone() is not None:
            print("A member with this mobile number already exists!")
            return

        m = member(member_name, mobile, email, age, plan, joining_date)

        query = "INSERT INTO members (member_name,mobile,email,age,plan,joining_date) VALUES (%s,%s,%s,%s,%s,%s)"
        values = (m.member_name, m.mobile, m.email, m.age, m.plan, m.joining_date)

        cursor.execute(query, values)
        conn.commit()
        print("Member added successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#view all members
def view_member():
    """Display all members."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM members")
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("No members found.")
        else:
            for row in rows:
                print(f"ID: {row[0]}, Name: {row[1]}, Mobile: {row[2]}, Email: {row[3]}, Age: {row[4]}, Plan: {row[5]}, Joining Date: {row[6]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#search member
def search_member():
    """Search for a member by name."""
    name = get_search("Enter member name to search: ")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM members WHERE member_name LIKE %s", ('%' + name + '%',))
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("Member not found")
        else:
            for row in rows:
                print(f"ID: {row[0]}, Name: {row[1]}, Mobile: {row[2]}, Email: {row[3]}, Age: {row[4]}, Plan: {row[5]}, Joining Date: {row[6]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#update member
def update_member():
    """Update mobile and plan of a member."""
    member_id = get_int("Enter member id to update: ", 1, None, "Member id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # check the member exists before asking for new details
        cursor.execute("SELECT member_name FROM members WHERE member_id=%s", (member_id,))
        if cursor.fetchone() is None:
            print("No member found with the given ID.")
            return

        mobile = get_mobile("Enter new mobile number: ")
        plan = get_option("Enter new plan (Monthly/Quarterly/Yearly): ", PLAN_OPTIONS, "plan")

        # new mobile must not belong to another member
        cursor.execute("SELECT member_id FROM members WHERE mobile=%s AND member_id<>%s", (mobile, member_id))
        if cursor.fetchone() is not None:
            print("Another member already uses this mobile number!")
            return

        cursor.execute("UPDATE members SET mobile=%s, plan=%s WHERE member_id=%s", (mobile, plan, member_id))
        conn.commit()
        print("Member updated successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#delete member
def delete_member():
    """Delete a member by ID."""
    member_id = get_int("Enter member id to delete: ", 1, None, "Member id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT member_name FROM members WHERE member_id=%s", (member_id,))
        row = cursor.fetchone()
        if row is None:
            print("No member found with the given ID.")
            return

        if not get_yes_no("Delete " + str(row[0]) + " and all payments? (y/n): "):
            print("Delete cancelled.")
            return

        cursor.execute("DELETE FROM members WHERE member_id=%s", (member_id,))
        conn.commit()
        print("Member deleted successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()
