from routes.auth import get_db
from flask import Blueprint, render_template, session, flash, redirect, url_for


cooplink_dash = Blueprint("cooplink_dash", __name__)

#------------------ COOPLINK ----------------------
@cooplink_dash.route("/store_site")
def store_site():
    db=get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM beilo_products ORDER BY id DESC")
    products = cursor.fetchall()
    return render_template("stores/store-site.html", products=products)

#------------------ END COOPLINK ----------------------


# ----------------- DASHBOARDS -----------------
@cooplink_dash.route("/dashboard")
def dashboard():
    if not session.get('user_id'):
        flash("Please log in to access the dashboard.")
        return redirect(url_for('log_in'))
    return render_template("dashboard/cooplink_dashboard.html")

#----------------- COOPLINK DASHBOARD -----------------

@cooplink_dash.route("/dashboard-COOPLINK")
def dashboard_COOPLINK():
    if 'user_id' not in session:
        return redirect(url_for('log_in'))
    if session.get('system'):
        return render_template("dashboard/cooplink.html")

#----------------- END COOPLINK DASHBOARD -----------------


#---------------------- COOOPLINK DASHBOARD CONTINUATION -----------------
#--------------------- ADD USER -----------------
@cooplink_dash.route("/add_user")
def add_user():
    return render_template("feature/user_add.html")
#--------------------- END ADD USER -----------------
