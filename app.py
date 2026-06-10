from flask import Flask, render_template, request, redirect, url_for
from db import conn, cursor
import os
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session,
    url_for
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

app = Flask(__name__)
app.secret_key = "amar_secret_key"
import matplotlib.pyplot as plt
import os

def generate_charts():

    cursor.execute("""
    SELECT category,
           SUM(amount) AS total
    FROM transactions
    WHERE user_id=%s
    AND type='Expense'
    GROUP BY category
    """,
    (session["user_id"],))

    data = cursor.fetchall()

    if not data:
        return

    categories = [row["category"] for row in data]
    amounts = [float(row["total"]) for row in data]

    os.makedirs("static/charts", exist_ok=True)

    plt.figure(figsize=(6, 6))
    plt.pie(
        amounts,
        labels=categories,
        autopct="%1.1f%%"
    )

    plt.title("Expense Distribution")

    plt.savefig(
        "static/charts/pie_chart.png",
        bbox_inches="tight"
    )

    plt.close()

# ---------------------------
# Helper Functions
# ---------------------------

cursor.execute("""
SELECT category,
SUM(amount)
FROM transactions
WHERE type='Expense'
GROUP BY category
""")

data = cursor.fetchall()

categories = [
    row['category']
    for row in data
]

amounts = [
    row['SUM(amount)']
    for row in data
]


# ---------------------------
# Dashboard
# ---------------------------
@app.route("/")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        SELECT *
        FROM transactions
        WHERE user_id=%s
        ORDER BY id DESC
        """,
        (session["user_id"],)
    )

    transactions = cursor.fetchall()

    cursor.execute(
        """
        SELECT SUM(amount) AS total
        FROM transactions
        WHERE user_id=%s
        AND type='Income'
        """,
        (session["user_id"],)
    )

    income_result = cursor.fetchone()

    total_income = (
        income_result["total"]
        if income_result["total"]
        else 0
    )

    cursor.execute(
        """
        SELECT SUM(amount) AS total
        FROM transactions
        WHERE user_id=%s
        AND type='Expense'
        """,
        (session["user_id"],)
    )

    expense_result = cursor.fetchone()

    total_expense = (
        expense_result["total"]
        if expense_result["total"]
        else 0
    )

    balance = total_income - total_expense
    generate_charts()

    return render_template(
        "dashboard.html",
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance
    )
# ---------------------------
# Add Transaction
# ---------------------------

@app.route("/add", methods=["GET", "POST"])
def add_transaction():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        title = request.form["title"]
        amount = request.form["amount"]
        category = request.form["category"]
        transaction_type = request.form["type"]
        date = request.form["date"]

        cursor.execute("""
        INSERT INTO transactions
        (
            user_id,
            title,
            amount,
            category,
            type,
            date
        )
        VALUES
        (%s,%s,%s,%s,%s,%s)
        """,
        (
            session["user_id"],
            title,
            amount,
            category,
            transaction_type,
            date
        ))

        conn.commit()

        return redirect("/")

    return render_template("add_transaction.html")


# ---------------------------
# Edit Transaction
# ---------------------------
@app.route(
    "/edit/<int:id>",
    methods=["GET","POST"]
)
def edit_transaction(id):

    if request.method == "POST":

        title = request.form["title"]
        amount = request.form["amount"]
        category = request.form["category"]
        transaction_type = request.form["type"]
        date = request.form["date"]

        cursor.execute("""
            UPDATE transactions
            SET
                title=%s,
                amount=%s,
                category=%s,
                type=%s,
                date=%s
            WHERE id=%s
        """,
        (
            title,
            amount,
            category,
            transaction_type,
            date,
            id
        ))

        conn.commit()

        return redirect("/")

    cursor.execute(
        """
        SELECT *
        FROM transactions
        WHERE id=%s
        """,
        (id,)
    )

    transaction = cursor.fetchone()

    return render_template(
        "edit_transaction.html",
        transaction=transaction
    )

# ---------------------------
# Delete Transaction
# ---------------------------

@app.route("/delete/<int:id>")
def delete_transaction(id):

    cursor.execute(
        """
        DELETE FROM transactions
        WHERE id=%s
        """,
        (id,)
    )

    conn.commit()

    return redirect("/")


#--------------------------
# Sign up
#-------------------------
@app.route(
    "/signup",
    methods=["GET","POST"]
)
def signup():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        cursor.execute("""
        INSERT INTO users
        (
            username,
            email,
            password
        )
        VALUES
        (%s,%s,%s)
        """,
        (
            username,
            email,
            hashed_password
        ))

        conn.commit()

        return redirect("/login")

    return render_template(
        "signup.html"
    )

#-----------------------
# log in
#-----------------------
@app.route(
    "/login",
    methods=["GET","POST"]
)
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cursor.execute(
            """
            SELECT *
            FROM users
            WHERE email=%s
            """,
            (email,)
        )

        user = cursor.fetchone()

        if user and check_password_hash(
            user["password"],
            password
        ):

            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect("/")

    return render_template(
        "login.html"
    )
#------------------------
# log out rout
#------------------------
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")
#--------------------------
#profile page
#--------------------------
@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE id=%s
        """,
        (session["user_id"],)
    )

    user = cursor.fetchone()

    return render_template(
        "profile.html",
        user=user
    )

# ---------------------------
# Run App
# ---------------------------

if __name__ == "__main__":
    app.run(
        debug=True
    )