import mysql.connector
from mysql.connector import Error
from decimal import Decimal, InvalidOperation

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="student_db"
)
conn = get_connection()

def run_query(query, values=None, fetch=False):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(query, values or ())

        if fetch:
            return cursor.fetchall()

        connection.commit()
        return cursor.rowcount

    except Error as error:
        if connection and connection.is_connected():
            connection.rollback()
        print("Database error:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def format_money(amount):
    return f"₹{amount or 0:,.2f}"

def add_student():
    try:
        reg_no = int(input("Registration number: "))
        name = input("Student name: ").strip()
        course = input("Course name: ").strip()
        total_fees = Decimal(input("Total fees: "))
        paid_fees = Decimal(input("Paid fees: "))

        if not name or not course:
            print("Student name and course cannot be empty.")
            return

        if total_fees < 0 or paid_fees < 0 or paid_fees > total_fees:
            print("Invalid fees. Paid fees must be between 0 and total fees.")
            return

        result = run_query(
            """INSERT INTO students
               (reg_no, student_name, course_name, total_fees, paid_fees)
               VALUES (%s, %s, %s, %s, %s)""",
            (reg_no, name, course, total_fees, paid_fees)
        )

        if result is not None:
            print("Student added successfully.")

    except ValueError:
        print("Registration number must be a whole number.")
    except InvalidOperation:
        print("Enter valid numbers for the fees.")


def update_student():
    try:
        reg_no = int(input("Registration number to update: "))
        name = input("New student name: ").strip()
        course = input("New course name: ").strip()
        total_fees = Decimal(input("New total fees: "))
        paid_fees = Decimal(input("New paid fees: "))

        if not name or not course:
            print("Student name and course cannot be empty.")
            return

        if total_fees < 0 or paid_fees < 0 or paid_fees > total_fees:
            print("Invalid fees. Paid fees must be between 0 and total fees.")
            return

        result = run_query(
            """UPDATE students
               SET student_name = %s,
                   course_name = %s,
                   total_fees = %s,
                   paid_fees = %s
               WHERE reg_no = %s""",
            (name, course, total_fees, paid_fees, reg_no)
        )

        if result is None:
            return
        elif result == 0:
            print("No student found, or the details were unchanged.")
        else:
            print("Student updated successfully.")

    except ValueError:
        print("Registration number must be a whole number.")
    except InvalidOperation:
        print("Enter valid numbers for the fees.")

def delete_student():
    try:
        reg_no = int(input("Registration number to delete: "))

        result = run_query(
            "DELETE FROM students WHERE reg_no = %s",
            (reg_no,)
        )

        if result is None:
            return
        elif result == 0:
            print("No student found with that registration number.")
        else:
            print("Student deleted successfully.")

    except ValueError:
        print("Registration number must be a whole number.")

def display_students(rows):
    if not rows:
        print("No student records found.")
        return

    print(f"{'Reg No':<10} {'Name':<22} {'Course':<20} {'Total Fees':>14} {'Paid Fees':>14}")
    print("-" * 84)

    for reg_no, name, course, total, paid in rows:
        print(
            f"{reg_no:<10} {name:<22} {course:<20} "
            f"{format_money(total):>14} {format_money(paid):>14}"
        )

def view_all_students():
    rows = run_query(
        """SELECT reg_no, student_name, course_name, total_fees, paid_fees
           FROM students
           ORDER BY reg_no""",
        fetch=True
    )

    if rows is not None:
        display_students(rows)

def search_student_by_reg():
    try:
        reg_no = int(input("Registration number to search: "))

        rows = run_query(
            """SELECT reg_no, student_name, course_name, total_fees, paid_fees
               FROM students
               WHERE reg_no = %s""",
            (reg_no,),
            fetch=True
        )

        if rows is not None:
            display_students(rows)

    except ValueError:
        print("Registration number must be a whole number.")

def view_students_by_course():
    course = input("Course name: ").strip()

    rows = run_query(
        """SELECT reg_no, student_name, course_name, total_fees, paid_fees
           FROM students
           WHERE course_name = %s
           ORDER BY student_name""",
        (course,),
        fetch=True
    )

    if rows is not None:
        display_students(rows)

def calculate_total_revenue():
    rows = run_query(
        "SELECT SUM(paid_fees) FROM students",
        fetch=True
    )

    if rows is not None:
        print("Total fees collected:", format_money(rows[0][0]))

def calculate_pending_fees():
    rows = run_query(
        "SELECT SUM(total_fees - paid_fees) FROM students",
        fetch=True
    )

    if rows is not None:
        print("Total pending fees:", format_money(rows[0][0]))

def count_total_students():
    rows = run_query(
        "SELECT COUNT(*) FROM students",
        fetch=True
    )

    if rows is not None:
        print("Total registered students:", rows[0][0])


def count_students_by_course():
    rows = run_query(
        """SELECT course_name, COUNT(*)
           FROM students
           GROUP BY course_name
           ORDER BY course_name""",
        fetch=True
    )

    if rows is not None:
        print("Number of students in each course:")
        for course, count in rows:
            print(f"{course}: {count}")


def count_completed_students():
    rows = run_query(
        "SELECT COUNT(*) FROM students WHERE paid_fees = total_fees",
        fetch=True
    )

    if rows is not None:
        print("Students who completed fee payment:", rows[0][0])

def count_pending_students():
    rows = run_query(
        "SELECT COUNT(*) FROM students WHERE paid_fees < total_fees",
        fetch=True
    )

    if rows is not None:
        print("Students with pending fees:", rows[0][0])

def display_pending_fees_status():
    rows = run_query(
        """SELECT reg_no, student_name, course_name, total_fees, paid_fees,
                  total_fees - paid_fees AS pending_fees
           FROM students
           WHERE paid_fees < total_fees
           ORDER BY pending_fees DESC""",
        fetch=True
    )

    if rows is None:
        return

    if not rows:
        print("No students have pending fees.")
        return

    print(
        f"{'Reg No':<10} {'Name':<20} {'Course':<18} "
        f"{'Total Fees':>14} {'Paid Fees':>14} {'Pending':>14}"
    )
    print("-" * 96)

    for reg_no, name, course, total, paid, pending in rows:
        print(
            f"{reg_no:<10} {name:<20} {course:<18} "
            f"{format_money(total):>14} {format_money(paid):>14} "
            f"{format_money(pending):>14}"
        )

def display_course_revenue():
    rows = run_query(
        """SELECT course_name, SUM(paid_fees)
           FROM students
           GROUP BY course_name
           ORDER BY course_name""",
        fetch=True
    )

    if rows is not None:
        print("Fees collected by course:")
        for course, revenue in rows:
            print(f"{course}: {format_money(revenue)}")

def display_course_revenue():
    rows = run_query(
        """SELECT course_name, SUM(paid_fees)
           FROM students
           GROUP BY course_name
           ORDER BY course_name""",
        fetch=True
    )

    if rows is not None:
        print("Fees collected by course:")
        for course, revenue in rows:
            print(f"{course}: {format_money(revenue)}")


def display_top_fee_pending_students():
    rows = run_query(
        """SELECT reg_no, student_name, course_name,
                  total_fees - paid_fees AS pending_fees
           FROM students
           WHERE total_fees - paid_fees = (
               SELECT MAX(total_fees - paid_fees)
               FROM students
           )
           AND paid_fees < total_fees
           ORDER BY reg_no""",
        fetch=True
    )

    if rows is None:
        return

    if not rows:
        print("No students have pending fees.")
        return

    print("Student(s) with the highest pending fees:")
    for reg_no, name, course, pending in rows:
        print(
            f"Reg No: {reg_no} | Name: {name} | "
            f"Course: {course} | Pending: {format_money(pending)}"
        )

def display_course_fee_summary():
    rows = run_query(
        """SELECT course_name,
                  SUM(total_fees),
                  SUM(paid_fees),
                  SUM(total_fees - paid_fees)
           FROM students
           GROUP BY course_name
           ORDER BY course_name""",
        fetch=True
    )

    if rows is None:
        return

    print(f"{'Course':<20} {'Total Fees':>14} {'Collected':>14} {'Pending':>14}")
    print("-" * 68)

    for course, total, collected, pending in rows:
        print(
            f"{course:<20} {format_money(total):>14} "
            f"{format_money(collected):>14} {format_money(pending):>14}"
        )

def main():
    while True:
        print("""
========== STUDENT MANAGEMENT SYSTEM ==========
1. Add Student
2. Update Student
3. Delete Student
4. View All Students
5. Search Student by Registration Number
6. View Students by Course
7. Calculate Total Revenue
8. Calculate Total Pending Fees
9. Count Total Students
10. Course-wise Student Count
11. Count Students with Completed Fees
12. Count Students with Pending Fees
13. Display Pending Fees Status
14. Display Course-wise Revenue
15. Display Students with Highest Pending Fees
16. Display Course-wise Fee Summary
0. Exit
""")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            update_student()
        elif choice == "3":
            delete_student()
        elif choice == "4":
            view_all_students()
        elif choice == "5":
            search_student_by_reg()
        elif choice == "6":
            view_students_by_course()
        elif choice == "7":
            calculate_total_revenue()
        elif choice == "8":
            calculate_pending_fees()
        elif choice == "9":
            count_total_students()
        elif choice == "10":
            count_students_by_course()
        elif choice == "11":
            count_completed_students()
        elif choice == "12":
            count_pending_students()
        elif choice == "13":
            display_pending_fees_status()
        elif choice == "14":
            display_course_revenue()
        elif choice == "15":
            display_top_fee_pending_students()
        elif choice == "16":
            display_course_fee_summary()
        elif choice == "0":
            print("Thank you for using the Student Management System.")
            break
        else:
            print("Invalid choice. Enter a number from 0 to 16.")


if __name__ == "__main__":
    try:
        main()
    except Error as error:
        print("Could not connect to MySQL:", error)