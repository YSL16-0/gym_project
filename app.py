"""Gym Membership Management System - web front end (Flask).
Run with:  python app.py   then open http://127.0.0.1:5000
It uses the same MySQL database, models and validation rules as main.py."""
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector

from services import web_services as ws
from services.auth_service import STAFF_USERNAME, STAFF_PASSWORD
from utils.validations import PLAN_OPTIONS, APP_OPTIONS
from utils.web_validation import (validate_member, validate_plan, validate_trainer,
                                  validate_payment, check_mobile)

app = Flask(__name__)
app.secret_key = "change-this-secret-key"      # needed for login sessions and flash messages


# ------------------------- login helpers -------------------------
@app.context_processor
def inject_user():
    """Make role and user name available in every template."""
    return {"role": session.get("role"), "user_name": session.get("user_name")}


def staff_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if session.get("role") != "staff":
            flash("Please log in as staff first.", "error")
            return redirect(url_for("login_staff"))
        return view(*args, **kwargs)
    return wrapper


def member_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if session.get("role") != "member":
            flash("Please log in as a member first.", "error")
            return redirect(url_for("login_member"))
        return view(*args, **kwargs)
    return wrapper


@app.errorhandler(mysql.connector.Error)
def handle_database_error(error):
    """Any MySQL problem shows a friendly page instead of a crash."""
    return render_template("error.html", message=str(error)), 500


# ------------------------- public pages -------------------------
@app.route("/")
def index():
    if session.get("role") == "staff":
        return redirect(url_for("staff_dashboard"))
    if session.get("role") == "member":
        return redirect(url_for("member_home"))
    return render_template("index.html")


@app.route("/staff/login", methods=["GET", "POST"])
def login_staff():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if username == STAFF_USERNAME and password == STAFF_PASSWORD:
            session.clear()
            session["role"] = "staff"
            session["user_name"] = "Staff"
            flash("Login successful! Welcome, staff.", "success")
            return redirect(url_for("staff_dashboard"))
        flash("Wrong username or password!", "error")
    return render_template("login.html", title="Staff login", subtitle="Staff can manage everything.",
                           fields=[("username", "Username", "text"), ("password", "Password", "password")])


@app.route("/member/login", methods=["GET", "POST"])
def login_member():
    if request.method == "POST":
        member_id = request.form.get("member_id", "").strip()
        mobile = request.form.get("mobile", "").strip()
        if not member_id.isdigit():
            flash("Member id must be a number.", "error")
        elif mobile == "":
            flash("Mobile number cannot be empty.", "error")
        else:
            found = ws.member_login(int(member_id), mobile)
            if found is None:
                flash("Wrong member id or mobile number!", "error")
            else:
                session.clear()
                session["role"] = "member"
                session["member_id"] = found["member_id"]
                session["user_name"] = found["member_name"]
                flash("Login successful! Welcome, " + found["member_name"] + ".", "success")
                return redirect(url_for("member_home"))
    return render_template("login.html", title="Member login",
                           subtitle="Use your member id and registered mobile number.",
                           fields=[("member_id", "Member id", "text"), ("mobile", "Mobile number", "password")])


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))


# ------------------------- staff: dashboard -------------------------
@app.route("/staff")
@staff_required
def staff_dashboard():
    recent = ws.get_members()[-5:][::-1]
    return render_template("dashboard.html", stats=ws.get_stats(), recent=recent)


# ------------------------- staff: members -------------------------
def member_fields(values):
    return [
        {"name": "member_name", "label": "Full name", "type": "text", "value": values.get("member_name", "")},
        {"name": "mobile", "label": "Mobile number", "type": "tel", "value": values.get("mobile", ""),
         "help": "10 digits, starting with 6, 7, 8 or 9"},
        {"name": "email", "label": "Email", "type": "text", "value": values.get("email", "")},
        {"name": "age", "label": "Age", "type": "number", "value": values.get("age", ""),
         "help": "Must be above 12 (13 to 80)"},
        {"name": "plan", "label": "Plan", "type": "select", "value": values.get("plan", "Monthly"),
         "options": [(p, p) for p in PLAN_OPTIONS]},
        {"name": "joining_date", "label": "Joining date", "type": "date", "value": values.get("joining_date", "")},
    ]


@app.route("/staff/members")
@staff_required
def staff_members():
    q = request.args.get("q", "").strip()
    columns = [("member_id", "ID"), ("member_name", "Name"), ("mobile", "Mobile"), ("email", "Email"),
               ("age", "Age"), ("plan", "Plan"), ("joining_date", "Joined")]
    return render_template("table.html", title="Members", columns=columns, rows=ws.get_members(q),
                           id_key="member_id", q=q, search=True, empty="No members found.",
                           add_url=url_for("staff_member_add"), add_label="Add member",
                           edit_endpoint="staff_member_edit", delete_endpoint="staff_member_delete")


@app.route("/staff/members/add", methods=["GET", "POST"])
@staff_required
def staff_member_add():
    values, errors = {}, {}
    if request.method == "POST":
        values, errors = validate_member(request.form)
        if "mobile" not in errors and ws.member_mobile_taken(values["mobile"]):
            errors["mobile"] = "A member with this mobile number already exists."
        if not errors:
            ws.add_member(values)
            flash("Member added successfully!", "success")
            return redirect(url_for("staff_members"))
    return render_template("form.html", title="Add member", fields=member_fields(values), errors=errors,
                           submit_label="Save member", back_url=url_for("staff_members"))


@app.route("/staff/members/<int:item_id>/edit", methods=["GET", "POST"])
@staff_required
def staff_member_edit(item_id):
    current = ws.get_member(item_id)
    if current is None:
        flash("No member found with the given ID.", "error")
        return redirect(url_for("staff_members"))
    values, errors = current, {}
    if request.method == "POST":
        values, errors = validate_member(request.form)
        if "mobile" not in errors and ws.member_mobile_taken(values["mobile"], item_id):
            errors["mobile"] = "Another member already uses this mobile number."
        if not errors:
            ws.update_member(item_id, values)
            flash("Member updated successfully!", "success")
            return redirect(url_for("staff_members"))
    return render_template("form.html", title="Edit member #" + str(item_id), fields=member_fields(values),
                           errors=errors, submit_label="Update member", back_url=url_for("staff_members"))


@app.route("/staff/members/<int:item_id>/delete", methods=["POST"])
@staff_required
def staff_member_delete(item_id):
    if ws.delete_member(item_id) == 0:
        flash("No member found with the given ID.", "error")
    else:
        flash("Member deleted successfully!", "success")
    return redirect(url_for("staff_members"))


# ------------------------- staff: plans -------------------------
def plan_fields(values):
    return [
        {"name": "plan_name", "label": "Plan name", "type": "select", "value": values.get("plan_name", "Monthly"),
         "options": [(p, p) for p in PLAN_OPTIONS]},
        {"name": "duration", "label": "Duration (months)", "type": "number", "value": values.get("duration", ""),
         "help": "1 to 36"},
        {"name": "fees", "label": "Fees (Rs.)", "type": "number", "value": values.get("fees", ""),
         "help": "100 to 100000"},
    ]


@app.route("/staff/plans")
@staff_required
def staff_plans():
    q = request.args.get("q", "").strip()
    columns = [("plan_id", "ID"), ("plan_name", "Plan"), ("duration", "Duration (months)"), ("fees", "Fees (Rs.)")]
    return render_template("table.html", title="Plans", columns=columns, rows=ws.get_plans(q),
                           id_key="plan_id", q=q, search=True, empty="No plans found.",
                           add_url=url_for("staff_plan_add"), add_label="Add plan",
                           edit_endpoint="staff_plan_edit", delete_endpoint="staff_plan_delete")


@app.route("/staff/plans/add", methods=["GET", "POST"])
@staff_required
def staff_plan_add():
    values, errors = {}, {}
    if request.method == "POST":
        values, errors = validate_plan(request.form)
        if "plan_name" not in errors and ws.plan_name_taken(values["plan_name"]):
            errors["plan_name"] = "This plan already exists."
        if not errors:
            ws.add_plan(values)
            flash("Plan added successfully!", "success")
            return redirect(url_for("staff_plans"))
    return render_template("form.html", title="Add plan", fields=plan_fields(values), errors=errors,
                           submit_label="Save plan", back_url=url_for("staff_plans"))


@app.route("/staff/plans/<int:item_id>/edit", methods=["GET", "POST"])
@staff_required
def staff_plan_edit(item_id):
    current = ws.get_plan(item_id)
    if current is None:
        flash("No plan found with the given ID.", "error")
        return redirect(url_for("staff_plans"))
    values, errors = current, {}
    if request.method == "POST":
        values, errors = validate_plan(request.form)
        if "plan_name" not in errors and ws.plan_name_taken(values["plan_name"], item_id):
            errors["plan_name"] = "This plan already exists."
        if not errors:
            ws.update_plan(item_id, values)
            flash("Plan updated successfully!", "success")
            return redirect(url_for("staff_plans"))
    return render_template("form.html", title="Edit plan #" + str(item_id), fields=plan_fields(values),
                           errors=errors, submit_label="Update plan", back_url=url_for("staff_plans"))


@app.route("/staff/plans/<int:item_id>/delete", methods=["POST"])
@staff_required
def staff_plan_delete(item_id):
    if ws.delete_plan(item_id) == 0:
        flash("No plan found with the given ID.", "error")
    else:
        flash("Plan deleted successfully!", "success")
    return redirect(url_for("staff_plans"))


# ------------------------- staff: trainers -------------------------
def trainer_fields(values):
    return [
        {"name": "trainer_name", "label": "Trainer name", "type": "text", "value": values.get("trainer_name", "")},
        {"name": "mobile", "label": "Mobile number", "type": "tel", "value": values.get("mobile", ""),
         "help": "10 digits, starting with 6, 7, 8 or 9"},
        {"name": "email", "label": "Email", "type": "text", "value": values.get("email", "")},
        {"name": "speciality", "label": "Speciality", "type": "text", "value": values.get("speciality", ""),
         "help": "For example Yoga, Cardio, Weights"},
        {"name": "joining_date", "label": "Joining date", "type": "date", "value": values.get("joining_date", "")},
    ]


@app.route("/staff/trainers")
@staff_required
def staff_trainers():
    q = request.args.get("q", "").strip()
    columns = [("trainer_id", "ID"), ("trainer_name", "Name"), ("mobile", "Mobile"), ("email", "Email"),
               ("speciality", "Speciality"), ("joining_date", "Joined")]
    return render_template("table.html", title="Trainers", columns=columns, rows=ws.get_trainers(q),
                           id_key="trainer_id", q=q, search=True, empty="No trainers found.",
                           add_url=url_for("staff_trainer_add"), add_label="Add trainer",
                           edit_endpoint="staff_trainer_edit", delete_endpoint="staff_trainer_delete")


@app.route("/staff/trainers/add", methods=["GET", "POST"])
@staff_required
def staff_trainer_add():
    values, errors = {}, {}
    if request.method == "POST":
        values, errors = validate_trainer(request.form)
        if "mobile" not in errors and ws.trainer_mobile_taken(values["mobile"]):
            errors["mobile"] = "A trainer with this mobile number already exists."
        if not errors:
            ws.add_trainer(values)
            flash("Trainer added successfully!", "success")
            return redirect(url_for("staff_trainers"))
    return render_template("form.html", title="Add trainer", fields=trainer_fields(values), errors=errors,
                           submit_label="Save trainer", back_url=url_for("staff_trainers"))


@app.route("/staff/trainers/<int:item_id>/edit", methods=["GET", "POST"])
@staff_required
def staff_trainer_edit(item_id):
    current = ws.get_trainer(item_id)
    if current is None:
        flash("No trainer found with the given ID.", "error")
        return redirect(url_for("staff_trainers"))
    values, errors = current, {}
    if request.method == "POST":
        values, errors = validate_trainer(request.form)
        if "mobile" not in errors and ws.trainer_mobile_taken(values["mobile"], item_id):
            errors["mobile"] = "Another trainer already uses this mobile number."
        if not errors:
            ws.update_trainer(item_id, values)
            flash("Trainer updated successfully!", "success")
            return redirect(url_for("staff_trainers"))
    return render_template("form.html", title="Edit trainer #" + str(item_id), fields=trainer_fields(values),
                           errors=errors, submit_label="Update trainer", back_url=url_for("staff_trainers"))


@app.route("/staff/trainers/<int:item_id>/delete", methods=["POST"])
@staff_required
def staff_trainer_delete(item_id):
    if ws.delete_trainer(item_id) == 0:
        flash("No trainer found with the given ID.", "error")
    else:
        flash("Trainer deleted successfully!", "success")
    return redirect(url_for("staff_trainers"))


# ------------------------- staff: payments -------------------------
def payment_fields(values, with_member=True):
    fields = []
    if with_member:
        options = [(m[0], str(m[0]) + " - " + m[1]) for m in ws.member_options()]
        fields.append({"name": "member_id", "label": "Member", "type": "select",
                       "value": values.get("member_id", ""), "options": options})
    fields.append({"name": "paid", "label": "Has the member paid?", "type": "select",
                   "value": values.get("paid", "Yes"),
                   "options": [("Yes", "Yes - paid"), ("No", "No - not paid yet")]})
    fields.append({"name": "paid_by", "label": "Paid by (app)", "type": "select",
                   "value": values.get("paid_by", "GPay"),
                   "options": [(a, a) for a in APP_OPTIONS] + [("-", "- (not paid)")]})
    return fields


@app.route("/staff/payments")
@staff_required
def staff_payments():
    q = request.args.get("q", "").strip()
    columns = [("payment_id", "Payment ID"), ("member_id", "Member ID"), ("member_name", "Member"),
               ("paid", "Paid"), ("paid_by", "Paid by")]
    return render_template("table.html", title="Payments", columns=columns, rows=ws.get_payments(q),
                           id_key="payment_id", q=q, search=True, empty="No payments found.",
                           add_url=url_for("staff_payment_add"), add_label="Add payment",
                           edit_endpoint="staff_payment_edit", delete_endpoint="staff_payment_delete")


@app.route("/staff/payments/add", methods=["GET", "POST"])
@staff_required
def staff_payment_add():
    values, errors = {}, {}
    if request.method == "POST":
        values, errors = validate_payment(request.form)
        if "member_id" not in errors and ws.get_member(int(values["member_id"])) is None:
            errors["member_id"] = "Member not found."
        if not errors:
            ws.add_payment(values["member_id"], values["paid"], values["paid_by"])
            flash("Payment recorded successfully!", "success")
            return redirect(url_for("staff_payments"))
    return render_template("form.html", title="Add payment", fields=payment_fields(values), errors=errors,
                           submit_label="Save payment", back_url=url_for("staff_payments"))


@app.route("/staff/payments/<int:item_id>/edit", methods=["GET", "POST"])
@staff_required
def staff_payment_edit(item_id):
    current = ws.get_payment(item_id)
    if current is None:
        flash("No payment found with the given ID.", "error")
        return redirect(url_for("staff_payments"))
    values, errors = current, {}
    if request.method == "POST":
        values, errors = validate_payment(request.form, need_member=False)
        if not errors:
            ws.update_payment(item_id, values["paid"], values["paid_by"])
            flash("Payment updated successfully!", "success")
            return redirect(url_for("staff_payments"))
    title = "Edit payment #" + str(item_id) + " (" + current["member_name"] + ")"
    return render_template("form.html", title=title, fields=payment_fields(values, with_member=False),
                           errors=errors, submit_label="Update payment", back_url=url_for("staff_payments"))


@app.route("/staff/payments/<int:item_id>/delete", methods=["POST"])
@staff_required
def staff_payment_delete(item_id):
    if ws.delete_payment(item_id) == 0:
        flash("No payment found with the given ID.", "error")
    else:
        flash("Payment deleted successfully!", "success")
    return redirect(url_for("staff_payments"))


# ------------------------- member panel -------------------------
@app.route("/member")
@member_required
def member_home():
    me = ws.get_member(session["member_id"])
    if me is None:
        session.clear()
        flash("Your account no longer exists.", "error")
        return redirect(url_for("index"))
    return render_template("member_home.html", me=me)


@app.route("/member/plans")
@member_required
def member_plans():
    columns = [("plan_name", "Plan"), ("duration", "Duration (months)"), ("fees", "Fees (Rs.)")]
    return render_template("table.html", title="Plans", columns=columns, rows=ws.get_plans(),
                           id_key="plan_id", empty="No plans found.")


@app.route("/member/trainers")
@member_required
def member_trainers():
    columns = [("trainer_name", "Trainer"), ("speciality", "Speciality")]
    return render_template("table.html", title="Trainers", columns=columns, rows=ws.get_trainers_for_member(),
                           id_key="trainer_name", empty="No trainers found.")


@app.route("/member/payments")
@member_required
def member_payments():
    columns = [("payment_id", "Payment ID"), ("paid", "Paid"), ("paid_by", "Paid by")]
    return render_template("table.html", title="My payments", columns=columns,
                           rows=ws.get_member_payments(session["member_id"]),
                           id_key="payment_id", empty="No payments found.")


@app.route("/member/mobile", methods=["GET", "POST"])
@member_required
def member_mobile():
    errors = {}
    value = ""
    if request.method == "POST":
        value = request.form.get("mobile", "").strip()
        message = check_mobile(value)
        if message:
            errors["mobile"] = message
        elif ws.member_mobile_taken(value, session["member_id"]):
            errors["mobile"] = "Another member already uses this mobile number."
        if not errors:
            ws.update_member_mobile(session["member_id"], value)
            flash("Mobile number updated successfully!", "success")
            return redirect(url_for("member_home"))
    fields = [{"name": "mobile", "label": "New mobile number", "type": "tel", "value": value,
               "help": "10 digits, starting with 6, 7, 8 or 9. You will use it to log in next time."}]
    return render_template("form.html", title="Update my mobile number", fields=fields, errors=errors,
                           submit_label="Update mobile", back_url=url_for("member_home"))


if __name__ == "__main__":
    app.run(debug=True)
