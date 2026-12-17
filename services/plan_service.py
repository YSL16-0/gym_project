#functions
import mysql.connector
from database_.db import get_connection
from models.plan import plan
from utils.validations import get_option, get_int, get_yes_no, get_search, PLAN_OPTIONS


#add plan
def add_plan():
    """Add a new membership plan."""
    plan_name = get_option("Enter plan name (Monthly/Quarterly/Yearly): ", PLAN_OPTIONS, "plan")
    duration = get_int("Enter duration in months (1-36): ", 1, 36, "Duration")
    fees = get_int("Enter fees (100-100000): ", 100, 100000, "Fees")

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # same plan name should not be added twice
        cursor.execute("SELECT plan_id FROM plans WHERE plan_name=%s", (plan_name,))
        if cursor.fetchone() is not None:
            print("This plan already exists!")
            return

        p = plan(plan_name, duration, fees)

        query = "INSERT INTO plans (plan_name,duration,fees) VALUES (%s,%s,%s)"
        values = (p.plan_name, p.duration, p.fees)

        cursor.execute(query, values)
        conn.commit()
        print("Plan added successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#view all plans
def view_plan():
    """Display all plans."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM plans")
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("No plans found.")
        else:
            for row in rows:
                print(f"ID: {row[0]}, Plan: {row[1]}, Duration: {row[2]} months, Fees: {row[3]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#search plan
def search_plan():
    """Search for a plan by name."""
    name = get_search("Enter plan name to search: ")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM plans WHERE plan_name LIKE %s", ('%' + name + '%',))
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("Plan not found")
        else:
            for row in rows:
                print(f"ID: {row[0]}, Plan: {row[1]}, Duration: {row[2]} months, Fees: {row[3]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#update plan
def update_plan():
    """Update the fees of a plan."""
    plan_id = get_int("Enter plan id to update: ", 1, None, "Plan id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT plan_name FROM plans WHERE plan_id=%s", (plan_id,))
        if cursor.fetchone() is None:
            print("No plan found with the given ID.")
            return

        fees = get_int("Enter new fees (100-100000): ", 100, 100000, "Fees")
        cursor.execute("UPDATE plans SET fees=%s WHERE plan_id=%s", (fees, plan_id))
        conn.commit()
        print("Plan updated successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#delete plan
def delete_plan():
    """Delete a plan by ID."""
    plan_id = get_int("Enter plan id to delete: ", 1, None, "Plan id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT plan_name FROM plans WHERE plan_id=%s", (plan_id,))
        row = cursor.fetchone()
        if row is None:
            print("No plan found with the given ID.")
            return

        if not get_yes_no("Delete plan " + str(row[0]) + "? (y/n): "):
            print("Delete cancelled.")
            return

        cursor.execute("DELETE FROM plans WHERE plan_id=%s", (plan_id,))
        conn.commit()
        print("Plan deleted successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()
