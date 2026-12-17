"""Database connection helper for the Gym Management System."""

import mysql.connector

def get_connection():
    """Create and return a MySQL database connection."""
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="dammproot",
        database="gym_db",
    )
    return conn
