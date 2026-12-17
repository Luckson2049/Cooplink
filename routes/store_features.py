from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
import os
import psycopg2
from psycopg2.extras import RealDictCursor
import uuid
from decimal import Decimal
from urllib.parse import quote


from itertools import product



database = Blueprint("database", __name__)

def get_db():
    return psycopg2.connect(os.getenv("DATABASE_URL"), cursor_factory=RealDictCursor)

store_features = Blueprint("store_features", __name__)

#Store_routes

#-----------CATALOG------------

@store_features.route("/Catalog")
def catalog():
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM beilo_products")
        products = cursor.fetchall()
        return render_template("stores/store-site.html", products=products)

#-----------END CATALOG -------


@store_features.route("/users")
def user_management():
    return render_template("shop/store/templates/features/users.html")

@store_features.route("/access control")
def access():
    return render_template("shop/store/templates/features/acess.html")

@store_features.route("/resources")
def resources():
    return render_template("shop/store/templates/features/resources.html")

@store_features.route("/orders")
def order_management():
    return render_template("shop/store/templates/features/order_management.html")

@store_features.route("/sales")
def sales():
    return render_template("shop/store/templates/features/sales.html")

@store_features.route("/records")
def records():
    return render_template("shop/store/templates/features/records.html")

@store_features.route("/reports")
def reports():
    return render_template("shop/store/templates/features/reports.html")

@store_features.route("/reports")
def add_user():
    return render_template("shop/store/templates/features/reports.html")
#------------------ END STORE FEATURES -----------------------

#------------------ BUYING REQUEST -----------------------
@store_features.route("/successfull_order/<int:id>", methods=["POST"])
def successfull_order(id):
   db = get_db()
   cursor = db.cursor()
   try:
       #----------RETRIEVING THE PRODUCT USING ITS ID---------
       cursor.execute("SELECT * FROM beilo_products WHERE id = %s",(id,))
       product = cursor.fetchone()

       


       if request.method == "POST":
           phone = request.form["phone_number"]
           quantity = int(request.form["quantity"])
           #--------------RETRIEVING PRICE AND CALC TOTAL PRICE------
           price = Decimal(str(product["price"]))
           total_price = price * quantity
           #-----------------------------------------------------
           size = request.form["size"]
           order_number = "ORD-" + uuid.uuid4().hex[:4].upper()
           

           
           
           #-------GETTING ACTUAL PRODUCT----------
           product_name = product["name"]

           #---------INSERTING THE ORDER-----------
           cursor.execute("""INSERT INTO orders (product_name, phone_number, quantity, size, order_number, price, total) VALUES (%s, %s, %s, %s, %s, %s, %s) """, (product_name,phone, quantity, size, order_number, price, total_price))
           db.commit()

           #------------ WHATSAPP BUTTON ------------
           #------------ SHOP OWNER'S NUMBER -----------
           shop_phone = "+260779466864"

           #------------ PREPARING WHATSAPP MESSAGE ------------
           message = f"""
order number: {order_number}
product: {product_name}
price: K{price}
quantity: {quantity}
total: k{total_price}
size: {size}
customer phone: {phone}"""

           #-------------GENERATE THE WHATSAPP URL ---------
           whatsapp_url = (
                f"https://wa.me/{shop_phone}?text={quote(message)}"
           )

           return redirect(whatsapp_url)

           cursor.close()
           db.close()

   except Exception as e:
           print("An err occured while trying to send the order, please try again later!:", e)
           db.rollback()

           return "unable to place order. Please try again.", 500
   return render_template("/shop/store/templates/features/request_buy.html", product = product)




