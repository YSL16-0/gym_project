"""Validation for the web front end.
Same rules as utils/validations.py, but these functions return an error
message (or None) instead of asking again, because a web form is sent once."""
import re
from datetime import datetime, date
from utils.validations import MIN_AGE, MAX_AGE, PLAN_OPTIONS, APP_OPTIONS


def check_name(value):
    if not re.fullmatch(r"[A-Za-z. ]{2,50}", value):
        return "Name must have only letters and spaces (2 to 50 characters)."
    return None


def check_text(value):
    if not re.fullmatch(r"[A-Za-z ]{2,30}", value):
        return "Use only letters (2 to 30 characters)."
    return None


def check_mobile(value):
    if not re.fullmatch(r"[6-9][0-9]{9}", value):
        return "Mobile must be 10 digits and start with 6, 7, 8 or 9."
    return None


def check_email(value):
    pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
    if not re.fullmatch(pattern, value) or len(value) > 50:
        return "Enter a valid email, for example name@gmail.com."
    return None


def check_age(value):
    if not value.isdigit():
        return "Age must be a whole number."
    age = int(value)
    if age < MIN_AGE:
        return "Age must be above 12 (minimum 13)."
    if age > MAX_AGE:
        return "Age cannot be more than " + str(MAX_AGE) + "."
    return None


def check_date(value):
    try:
        d = datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return "Enter a real date in YYYY-MM-DD format."
    if d.year < 2000:
        return "Year must be 2000 or later."
    if d > date.today():
        return "Date cannot be in the future."
    return None


def check_plan(value):
    if value not in PLAN_OPTIONS:
        return "Choose one of: " + ", ".join(PLAN_OPTIONS) + "."
    return None


def check_duration(value):
    if not value.isdigit() or not (1 <= int(value) <= 36):
        return "Duration must be a whole number from 1 to 36 months."
    return None


def check_fees(value):
    if not value.isdigit() or not (100 <= int(value) <= 100000):
        return "Fees must be a whole number from 100 to 100000."
    return None


def check_member_id(value):
    if not value.isdigit() or int(value) < 1:
        return "Choose a member."
    return None


def check_paid(value):
    if value not in ("Yes", "No"):
        return "Choose Yes or No."
    return None


def run_checks(form, rules):
    """Run every (field, checker) rule. Returns (values, errors)."""
    values = {}
    errors = {}
    for field, checker in rules:
        value = form.get(field, "").strip()
        values[field] = value
        message = checker(value)
        if message:
            errors[field] = message
    return values, errors


def validate_member(form):
    return run_checks(form, [("member_name", check_name), ("mobile", check_mobile),
                             ("email", check_email), ("age", check_age),
                             ("plan", check_plan), ("joining_date", check_date)])


def validate_plan(form):
    return run_checks(form, [("plan_name", check_plan), ("duration", check_duration),
                             ("fees", check_fees)])


def validate_trainer(form):
    return run_checks(form, [("trainer_name", check_name), ("mobile", check_mobile),
                             ("email", check_email), ("speciality", check_text),
                             ("joining_date", check_date)])


def validate_payment(form, need_member=True):
    rules = [("paid", check_paid)]
    if need_member:
        rules.insert(0, ("member_id", check_member_id))
    values, errors = run_checks(form, rules)
    paid_by = form.get("paid_by", "").strip()
    if values["paid"] == "Yes":
        if paid_by not in APP_OPTIONS:
            errors["paid_by"] = "Choose GPay or PhonePe."
    elif values["paid"] == "No":
        paid_by = "-"
    values["paid_by"] = paid_by
    return values, errors
