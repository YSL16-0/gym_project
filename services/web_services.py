"""Database functions used by the web front end (app.py).
The console program uses the other service files; this file does the same
database work but takes values as parameters instead of using input()."""
from datetime import date
from database_.db import get_connection
from models.member import member
from models.plan import plan
from models.trainer import trainer
from models.payment import payment

MEMBER_COLS = ["member_id", "member_name", "mobile", "email", "age", "plan", "joining_date"]
PLAN_COLS = ["plan_id", "plan_name", "duration", "fees"]
TRAINER_COLS = ["trainer_id", "trainer_name", "mobile", "email", "speciality", "joining_date"]
PAYMENT_COLS = ["payment_id", "member_id", "member_name", "paid", "paid_by"]


def run_query(sql, params=(), fetch=None, commit=False):
    """Open a connection, run one query, close the connection.
    fetch = 'all' -> list of rows, 'one' -> one row, None -> number of rows changed."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        if fetch == "all":
            result = cursor.fetchall()
        elif fetch == "one":
            result = cursor.fetchone()
        else:
            result = cursor.rowcount
        if commit:
            conn.commit()
        return result
    finally:
        if conn is not None:
            conn.close()


def to_dicts(rows, cols):
    """Turn rows (tuples) into dictionaries so templates can use names."""
    result = []
    for row in rows:
        item = {}
        for col, value in zip(cols, row):
            if isinstance(value, date):
                value = value.isoformat()[:10]
            item[col] = value
        result.append(item)
    return result


def to_dict(row, cols):
    if row is None:
        return None
    return to_dicts([row], cols)[0]


def like(text):
    return "%" + text + "%"


# ------------------------- members -------------------------
def get_members(search=""):
    sql = "SELECT " + ", ".join(MEMBER_COLS) + " FROM members"
    params = ()
    if search:
        sql += " WHERE member_name LIKE %s OR mobile LIKE %s"
        params = (like(search), like(search))
    sql += " ORDER BY member_id"
    return to_dicts(run_query(sql, params, fetch="all"), MEMBER_COLS)


def get_member(member_id):
    sql = "SELECT " + ", ".join(MEMBER_COLS) + " FROM members WHERE member_id=%s"
    return to_dict(run_query(sql, (member_id,), fetch="one"), MEMBER_COLS)


def member_mobile_taken(mobile, exclude_id=0):
    row = run_query("SELECT member_id FROM members WHERE mobile=%s AND member_id<>%s",
                    (mobile, exclude_id), fetch="one")
    return row is not None


def add_member(data):
    m = member(data["member_name"], data["mobile"], data["email"],
               int(data["age"]), data["plan"], data["joining_date"])
    sql = ("INSERT INTO members (member_name,mobile,email,age,plan,joining_date) "
           "VALUES (%s,%s,%s,%s,%s,%s)")
    run_query(sql, (m.member_name, m.mobile, m.email, m.age, m.plan, m.joining_date), commit=True)


def update_member(member_id, data):
    sql = ("UPDATE members SET member_name=%s, mobile=%s, email=%s, age=%s, plan=%s, "
           "joining_date=%s WHERE member_id=%s")
    run_query(sql, (data["member_name"], data["mobile"], data["email"], int(data["age"]),
                    data["plan"], data["joining_date"], member_id), commit=True)


def update_member_mobile(member_id, mobile):
    run_query("UPDATE members SET mobile=%s WHERE member_id=%s", (mobile, member_id), commit=True)


def delete_member(member_id):
    return run_query("DELETE FROM members WHERE member_id=%s", (member_id,), commit=True)


def member_login(member_id, mobile):
    """Returns the member (dict) if the id and mobile match, else None."""
    cols = ["member_id", "member_name"]
    row = run_query("SELECT member_id, member_name FROM members WHERE member_id=%s AND mobile=%s",
                    (member_id, mobile), fetch="one")
    return to_dict(row, cols)


def member_options():
    """(id, name) pairs for the member drop-down in the payment form."""
    return run_query("SELECT member_id, member_name FROM members ORDER BY member_name", fetch="all")


# ------------------------- plans -------------------------
def get_plans(search=""):
    sql = "SELECT " + ", ".join(PLAN_COLS) + " FROM plans"
    params = ()
    if search:
        sql += " WHERE plan_name LIKE %s"
        params = (like(search),)
    sql += " ORDER BY plan_id"
    return to_dicts(run_query(sql, params, fetch="all"), PLAN_COLS)


def get_plan(plan_id):
    sql = "SELECT " + ", ".join(PLAN_COLS) + " FROM plans WHERE plan_id=%s"
    return to_dict(run_query(sql, (plan_id,), fetch="one"), PLAN_COLS)


def plan_name_taken(plan_name, exclude_id=0):
    row = run_query("SELECT plan_id FROM plans WHERE plan_name=%s AND plan_id<>%s",
                    (plan_name, exclude_id), fetch="one")
    return row is not None


def add_plan(data):
    p = plan(data["plan_name"], int(data["duration"]), int(data["fees"]))
    run_query("INSERT INTO plans (plan_name,duration,fees) VALUES (%s,%s,%s)",
              (p.plan_name, p.duration, p.fees), commit=True)


def update_plan(plan_id, data):
    run_query("UPDATE plans SET plan_name=%s, duration=%s, fees=%s WHERE plan_id=%s",
              (data["plan_name"], int(data["duration"]), int(data["fees"]), plan_id), commit=True)


def delete_plan(plan_id):
    return run_query("DELETE FROM plans WHERE plan_id=%s", (plan_id,), commit=True)


# ------------------------- trainers -------------------------
def get_trainers(search=""):
    sql = "SELECT " + ", ".join(TRAINER_COLS) + " FROM trainers"
    params = ()
    if search:
        sql += " WHERE trainer_name LIKE %s OR speciality LIKE %s"
        params = (like(search), like(search))
    sql += " ORDER BY trainer_id"
    return to_dicts(run_query(sql, params, fetch="all"), TRAINER_COLS)


def get_trainer(trainer_id):
    sql = "SELECT " + ", ".join(TRAINER_COLS) + " FROM trainers WHERE trainer_id=%s"
    return to_dict(run_query(sql, (trainer_id,), fetch="one"), TRAINER_COLS)


def trainer_mobile_taken(mobile, exclude_id=0):
    row = run_query("SELECT trainer_id FROM trainers WHERE mobile=%s AND trainer_id<>%s",
                    (mobile, exclude_id), fetch="one")
    return row is not None


def add_trainer(data):
    t = trainer(data["trainer_name"], data["mobile"], data["email"],
                data["speciality"], data["joining_date"])
    sql = ("INSERT INTO trainers (trainer_name,mobile,email,speciality,joining_date) "
           "VALUES (%s,%s,%s,%s,%s)")
    run_query(sql, (t.trainer_name, t.mobile, t.email, t.speciality, t.joining_date), commit=True)


def update_trainer(trainer_id, data):
    sql = ("UPDATE trainers SET trainer_name=%s, mobile=%s, email=%s, speciality=%s, "
           "joining_date=%s WHERE trainer_id=%s")
    run_query(sql, (data["trainer_name"], data["mobile"], data["email"], data["speciality"],
                    data["joining_date"], trainer_id), commit=True)


def delete_trainer(trainer_id):
    return run_query("DELETE FROM trainers WHERE trainer_id=%s", (trainer_id,), commit=True)


def get_trainers_for_member():
    """Members only see trainer name and speciality (no phone or email)."""
    cols = ["trainer_name", "speciality"]
    return to_dicts(run_query("SELECT trainer_name, speciality FROM trainers ORDER BY trainer_id",
                              fetch="all"), cols)


# ------------------------- payments -------------------------
PAYMENT_SELECT = ("SELECT payments.payment_id, payments.member_id, members.member_name, "
                  "payments.paid, payments.paid_by "
                  "FROM payments JOIN members ON members.member_id = payments.member_id")


def get_payments(search=""):
    sql = PAYMENT_SELECT
    params = ()
    if search:
        sql += " WHERE members.member_name LIKE %s"
        params = (like(search),)
    sql += " ORDER BY payments.payment_id"
    return to_dicts(run_query(sql, params, fetch="all"), PAYMENT_COLS)


def get_payment(payment_id):
    sql = PAYMENT_SELECT + " WHERE payments.payment_id=%s"
    return to_dict(run_query(sql, (payment_id,), fetch="one"), PAYMENT_COLS)


def get_member_payments(member_id):
    cols = ["payment_id", "paid", "paid_by"]
    rows = run_query("SELECT payment_id, paid, paid_by FROM payments WHERE member_id=%s "
                     "ORDER BY payment_id", (member_id,), fetch="all")
    return to_dicts(rows, cols)


def add_payment(member_id, paid, paid_by):
    p = payment(int(member_id), paid, paid_by)
    run_query("INSERT INTO payments (member_id,paid,paid_by) VALUES (%s,%s,%s)",
              (p.member_id, p.paid, p.paid_by), commit=True)


def update_payment(payment_id, paid, paid_by):
    run_query("UPDATE payments SET paid=%s, paid_by=%s WHERE payment_id=%s",
              (paid, paid_by, payment_id), commit=True)


def delete_payment(payment_id):
    return run_query("DELETE FROM payments WHERE payment_id=%s", (payment_id,), commit=True)


# ------------------------- dashboard -------------------------
def count_rows(sql):
    return run_query(sql, fetch="one")[0]


def get_stats():
    return {
        "members": count_rows("SELECT COUNT(*) FROM members"),
        "plans": count_rows("SELECT COUNT(*) FROM plans"),
        "trainers": count_rows("SELECT COUNT(*) FROM trainers"),
        "paid": count_rows("SELECT COUNT(*) FROM payments WHERE paid='Yes'"),
        "unpaid": count_rows("SELECT COUNT(*) FROM payments WHERE paid='No'"),
    }
