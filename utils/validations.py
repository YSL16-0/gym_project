"""Input validation helpers for the Gym Management System.
Each function keeps asking until the user types a valid value."""
import re
from datetime import datetime, date

MIN_AGE = 13          # age must be above 12
MAX_AGE = 80
PLAN_OPTIONS = ["Monthly", "Quarterly", "Yearly"]
APP_OPTIONS = ["GPay", "PhonePe"]


def get_name(prompt):
    """Name: letters, spaces and dots only, 2 to 50 characters."""
    while True:
        name = input(prompt).strip()
        if re.fullmatch(r"[A-Za-z. ]{2,50}", name):
            return name
        print("Invalid name! Use only letters and spaces (2 to 50 characters).")


def get_text(prompt, label="value"):
    """Plain text such as speciality: letters and spaces only, 2 to 30 characters."""
    while True:
        text = input(prompt).strip()
        if re.fullmatch(r"[A-Za-z ]{2,30}", text):
            return text
        print("Invalid " + label + "! Use only letters (2 to 30 characters).")


def get_mobile(prompt):
    """Mobile: exactly 10 digits and must start with 6, 7, 8 or 9."""
    while True:
        mobile = input(prompt).strip()
        if re.fullmatch(r"[6-9][0-9]{9}", mobile):
            return mobile
        print("Invalid mobile number! It must be 10 digits and start with 6, 7, 8 or 9.")


def get_email(prompt):
    """Email: must look like name@domain.com."""
    while True:
        email = input(prompt).strip()
        pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
        if re.fullmatch(pattern, email) and len(email) <= 50:
            return email
        print("Invalid email! Example: name@gmail.com")


def get_age(prompt):
    """Age: a number above 12 (13 or more) and not more than MAX_AGE."""
    while True:
        value = input(prompt).strip()
        if not value.isdigit():
            print("Invalid age! Enter a whole number.")
            continue
        age = int(value)
        if age < MIN_AGE:
            print("Age must be above 12. Members below 13 are not allowed.")
        elif age > MAX_AGE:
            print("Age cannot be more than " + str(MAX_AGE) + ".")
        else:
            return age


def get_int(prompt, minimum=1, maximum=None, label="Number"):
    """Whole number between minimum and maximum."""
    while True:
        value = input(prompt).strip()
        if not value.isdigit():
            print(label + " must be a whole number.")
            continue
        number = int(value)
        if number < minimum:
            print(label + " must be at least " + str(minimum) + ".")
        elif maximum is not None and number > maximum:
            print(label + " cannot be more than " + str(maximum) + ".")
        else:
            return number


def get_date(prompt, allow_future=False):
    """Date in YYYY-MM-DD format. Must be a real date, not in the future."""
    while True:
        text = input(prompt).strip()
        try:
            d = datetime.strptime(text, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date! Use YYYY-MM-DD with a real date (example: 2026-10-17).")
            continue
        if d.year < 2000:
            print("Date is too old. Year must be 2000 or later.")
        elif not allow_future and d > date.today():
            print("Date cannot be in the future.")
        else:
            return d.isoformat()


def get_option(prompt, options, label="option"):
    """Value must be one of the given options (not case sensitive)."""
    while True:
        value = input(prompt).strip().lower()
        for option in options:
            if value == option.lower():
                return option
        print("Invalid " + label + "! Choose from: " + ", ".join(options))


def get_yes_no(prompt):
    """Returns True for y/yes and False for n/no."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please type y or n.")


def get_search(prompt):
    """Search text must not be empty."""
    while True:
        text = input(prompt).strip()
        if text != "":
            return text
        print("Search text cannot be empty.")
