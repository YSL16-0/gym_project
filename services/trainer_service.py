#functions
import mysql.connector
from database_.db import get_connection
from models.trainer import trainer
from utils.validations import (get_name, get_mobile, get_email, get_text, get_date,
                               get_int, get_yes_no, get_search)


#add trainer
def add_trainer():
    """Add a new trainer."""
    trainer_name = get_name("Enter trainer name: ")
    mobile = get_mobile("Enter mobile number: ")
    email = get_email("Enter email: ")
    speciality = get_text("Enter speciality (Yoga/Cardio/Weights): ", "speciality")
    joining_date = get_date("Enter joining date (YYYY-MM-DD): ")

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT trainer_id FROM trainers WHERE mobile=%s", (mobile,))
        if cursor.fetchone() is not None:
            print("A trainer with this mobile number already exists!")
            return

        t = trainer(trainer_name, mobile, email, speciality, joining_date)

        query = "INSERT INTO trainers (trainer_name,mobile,email,speciality,joining_date) VALUES (%s,%s,%s,%s,%s)"
        values = (t.trainer_name, t.mobile, t.email, t.speciality, t.joining_date)

        cursor.execute(query, values)
        conn.commit()
        print("Trainer added successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#view all trainers
def view_trainer():
    """Display all trainers."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM trainers")
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("No trainers found.")
        else:
            for row in rows:
                print(f"ID: {row[0]}, Name: {row[1]}, Mobile: {row[2]}, Email: {row[3]}, Speciality: {row[4]}, Joining Date: {row[5]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#search trainer
def search_trainer():
    """Search for a trainer by name."""
    name = get_search("Enter trainer name to search: ")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM trainers WHERE trainer_name LIKE %s", ('%' + name + '%',))
        rows = cursor.fetchall()
        if len(rows) == 0:
            print("Trainer not found")
        else:
            for row in rows:
                print(f"ID: {row[0]}, Name: {row[1]}, Mobile: {row[2]}, Email: {row[3]}, Speciality: {row[4]}, Joining Date: {row[5]}")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#update trainer
def update_trainer():
    """Update mobile and speciality of a trainer."""
    trainer_id = get_int("Enter trainer id to update: ", 1, None, "Trainer id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT trainer_name FROM trainers WHERE trainer_id=%s", (trainer_id,))
        if cursor.fetchone() is None:
            print("No trainer found with the given ID.")
            return

        mobile = get_mobile("Enter new mobile number: ")
        speciality = get_text("Enter new speciality: ", "speciality")

        cursor.execute("SELECT trainer_id FROM trainers WHERE mobile=%s AND trainer_id<>%s", (mobile, trainer_id))
        if cursor.fetchone() is not None:
            print("Another trainer already uses this mobile number!")
            return

        cursor.execute("UPDATE trainers SET mobile=%s, speciality=%s WHERE trainer_id=%s", (mobile, speciality, trainer_id))
        conn.commit()
        print("Trainer updated successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()


#delete trainer
def delete_trainer():
    """Delete a trainer by ID."""
    trainer_id = get_int("Enter trainer id to delete: ", 1, None, "Trainer id")
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT trainer_name FROM trainers WHERE trainer_id=%s", (trainer_id,))
        row = cursor.fetchone()
        if row is None:
            print("No trainer found with the given ID.")
            return

        if not get_yes_no("Delete trainer " + str(row[0]) + "? (y/n): "):
            print("Delete cancelled.")
            return

        cursor.execute("DELETE FROM trainers WHERE trainer_id=%s", (trainer_id,))
        conn.commit()
        print("Trainer deleted successfully!")
    except mysql.connector.Error as e:
        print("Database error:", e)
    finally:
        if conn is not None:
            conn.close()
