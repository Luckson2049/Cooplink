from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import psycopg2
from psycopg2.extras import RealDictCursor

auth = Blueprint("auth", __name__)
#----------------- MULTI SIGN UP -----------------

@auth.route("/auth/multi_signup")
def sign__up():
	return render_template('auth/multi_signup.html')

#----------------- END MULTI SIGN UP -----------------


#----------- Database connection -----------

def get_db():
    return psycopg2.connect(os.getenv("DATABASE_URL"), cursor_factory=RealDictCursor)

#----------- End Database connection -----------

# ----------------- SIGN UP -----------------
@auth.route("/sign_up", methods=["GET", "POST"])
def sign_up():
    if request.method == "POST":
        username = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        system = request.form['system']

        if password != confirm_password:
            flash("Passwords do not match")
            return redirect(url_for('sign_up'))

        hashed_password = generate_password_hash(password)

        db = get_db()
        cursor = db.cursor()
        try:
            cursor.execute("""
                INSERT INTO users (username, email, password, system)
                VALUES (%s, %s, %s, %s)
            """, (username, email, hashed_password, system))
            db.commit()
            flash("Account created successfully! Please log in.")
            return redirect(url_for('auth.log_in'))
        except sqlite3.IntegrityError:
            flash("Email already registered")
            return redirect(url_for('sign_up'))
        finally:
            db.close()

    return render_template("auth/multi_signup.html")
#----------------- END SIGN UP -----------------

# ----------------- LOG IN -----------------
@auth.route("/log_in", methods=["GET", "POST"])
def log_in():
    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']
        system = request.form['system']

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id, username, password, system FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        db.close()

        if user:
            user_id = user['id']
            username = user['username']
            hashed_password = user['password']
            user_system = user['system']

            if check_password_hash(hashed_password, password) and user_system == system:
                session.clear()  # Clear any existing session data
                session.permanent = True  # Makes the session permanent
                session['user_id'] = user_id
                session['username'] = username
                session['system'] = user_system
                session.modified = True  # Ensure session is marked as modified
                if user_system == "cooplink":
                    return redirect(url_for('cooplink_dash.dashboard'))
                elif user_system == "campus suite":
                    return redirect(url_for('campus_suite_dashboard'))
                elif user_system == "Beilo":
                    return redirect(url_for('store_dash.dashboard_store'))
                else:
                    flash("System not recognized for dashboard access.")
                    return redirect(url_for('log_in'))
        flash("Invalid credentials or system")
        return redirect(url_for('auth.log_in'))

    return render_template("auth/multi_login.html")
#---------------- END LOG IN -----------------

# ----------------- LOGOUT -----------------
@auth.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.")
    return redirect(url_for('auth.log_in'))
#----------------- END LOGOUT -----------------