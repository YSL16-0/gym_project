"""Gym Membership Management System - main program"""
import mysql.connector
from database_.db import get_connection
from services.member_service import add_member, view_member, search_member, update_member, delete_member
from services.plan_service import add_plan, view_plan, search_plan, update_plan, delete_plan
from services.trainer_service import add_trainer, view_trainer, search_trainer, update_trainer, delete_trainer
from services.payment_service import add_payment, view_payment, search_payment, update_payment, delete_payment
from services.auth_service import staff_login, member_login
from services.member_panel_service import view_my_profile, view_trainers_for_member, view_my_payments, update_my_mobile

# check connection once when program starts
try:
    conn = get_connection()
    print("Connection successful")
    conn.close()
except mysql.connector.Error as e:
    print("Could not connect to the database:", e)
    print("Check that MySQL is running and the password in database_/db.py is correct.")
    exit()


def get_choice():
    """Read a number from the user, return 0 if not a number."""
    try:
        return int(input("Enter your choice: "))
    except ValueError:
        print("Enter number only!!!")
        return 0


def staff_panel():
    """Staff panel - staff can use all the functions."""
    while True:
        print("\n===== STAFF PANEL =====")
        print("1. Member CRUD\n2. Plan CRUD\n3. Trainer CRUD\n4. Payment CRUD\n5. Logout")
        choice = get_choice()

        match choice:
            case 1:
                while True:
                    print("\n1. Add member\n2. View all members\n3. Search member\n4. Update member\n5. Delete member\n6. Back")
                    choice = get_choice()
                    match choice:
                        case 1: add_member()
                        case 2: view_member()
                        case 3: search_member()
                        case 4: update_member()
                        case 5: delete_member()
                        case 6: break
                        case _: print("Invalid choice!\nPlease try again")
            case 2:
                while True:
                    print("\n1. Add plan\n2. View all plans\n3. Search plan\n4. Update plan\n5. Delete plan\n6. Back")
                    choice = get_choice()
                    match choice:
                        case 1: add_plan()
                        case 2: view_plan()
                        case 3: search_plan()
                        case 4: update_plan()
                        case 5: delete_plan()
                        case 6: break
                        case _: print("Invalid choice!\nPlease try again")
            case 3:
                while True:
                    print("\n1. Add trainer\n2. View all trainers\n3. Search trainer\n4. Update trainer\n5. Delete trainer\n6. Back")
                    choice = get_choice()
                    match choice:
                        case 1: add_trainer()
                        case 2: view_trainer()
                        case 3: search_trainer()
                        case 4: update_trainer()
                        case 5: delete_trainer()
                        case 6: break
                        case _: print("Invalid choice!\nPlease try again")
            case 4:
                while True:
                    print("\n1. Add payment\n2. View all payments\n3. Search payment\n4. Update payment\n5. Delete payment\n6. Back")
                    choice = get_choice()
                    match choice:
                        case 1: add_payment()
                        case 2: view_payment()
                        case 3: search_payment()
                        case 4: update_payment()
                        case 5: delete_payment()
                        case 6: break
                        case _: print("Invalid choice!\nPlease try again")
            case 5:
                print("Staff logged out.")
                return
            case _:
                print("Invalid choice!\nPlease try again")


def member_panel(member_id):
    """Member panel - member can use only a few functions."""
    while True:
        print("\n===== MEMBER PANEL =====")
        print("1. View my profile\n2. View plans\n3. View trainers\n4. View my payments\n5. Update my mobile number\n6. Logout")
        choice = get_choice()

        match choice:
            case 1: view_my_profile(member_id)
            case 2: view_plan()
            case 3: view_trainers_for_member()
            case 4: view_my_payments(member_id)
            case 5: update_my_mobile(member_id)
            case 6:
                print("Member logged out.")
                return
            case _: print("Invalid choice!\nPlease try again")


# start of the program - choose a panel
while True:
    print("\n===== GYM MEMBERSHIP MANAGEMENT SYSTEM =====")
    print("1. Staff panel\n2. Member panel\n3. Exit")
    choice = get_choice()

    match choice:
        case 1:
            if staff_login():
                staff_panel()
        case 2:
            member_id = member_login()
            if member_id is not None:
                member_panel(member_id)
        case 3:
            print("Thank you!\nExiting from GMS")
            break
        case _:
            print("Invalid choice!\nPlease try again")
