
from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import current_app


#Products_Database
database = Blueprint("database", __name__)

def get_db():
    return psycopg2.connect(os.getenv("DATABASE_URL"), cursor_factory=RealDictCursor)



#------------------- STORE ---------------------------
store_dash = Blueprint("store_dash", __name__)

#----------------- STORE DASHBOARD -----------------

@store_dash.route("/dashboard-store")
def dashboard_store():
    if 'user_id' not in session:
        return redirect(url_for('auth.log_in'))

    db = get_db()
    cursor=db.cursor()
    
    cursor.execute( """  SELECT 
    orders.order_number,
    beilo_products.name AS product_name,
    orders.phone_number AS phone,
    orders.total AS total,
    orders.quantity,
    orders.created_at
    FROM orders
    JOIN beilo_products
    ON orders.id = beilo_products.id
    ORDER BY orders.created_at DESC

     """)

    orders = cursor.fetchall()


    #----------------- TOTAL ORDERS -----------------
   
    cursor.execute( """
    SELECT COUNT(*) As count
    FROM orders
    WHERE DATE(created_at) = CURRENT_DATE
    """ )
    todays_orders = cursor.fetchone()['count'] 


    #---------------- PENDING ORDERS -----------------
#------------------ COUNTING-PENDING-ORDERS -----------------
 
 
    cursor.execute( """
    SELECT COUNT(*) As count
    FROM orders
    WHERE status = 'pending'
    """ )
    pending_count = cursor.fetchone()['count']

#------------------ END COUNTING-PENDING-ORDERS -----------------

#------------------ DISPLAYING-PENDING-ORDERS -----------------
   
    cursor.execute( """ 
    SELECT * FROM orders
    WHERE status = 'pending'
    ORDER BY created_at DESC
    """,)
    pending_orders = cursor.fetchall()

#------------------ END PENDING ORDERS -----------------

    #------------------ COMPLETED ORDERS -----------------

#------------------ DISPLAYING-COMPLETED-ORDERS -----------------
    cursor.execute( """ 
    SELECT * FROM orders
    WHERE status = 'completed'
    ORDER BY created_at DESC
    """,)
    completed_orders = cursor.fetchall()

#------------------ END COMPLETED ORDERS -----------------



#------------------ ORDER STATUS UPDATE -----------------


    if request.method == "POST":
        order_id = request.form.get("order_id")
        if order_id:
            cursor.execute("""
            UPDATE orders
            SET status = 'completed'
            WHERE id = %s
        """,(order_id,))
            db.commit()

#------------------ END ORDER STATUS UPDATE -----------------

#------------------ LIVE ORDER TRACKING ---------------------



#------------------ END-LIVE-ORDER-TRACKING ------------------

    return render_template("store.html", orders=orders,todays_orders=todays_orders,pending_orders=pending_orders,completed_orders=completed_orders,pending_count=pending_count)


#------------------- ORDER CONTROL ----------------
@store_dash.route("/complete/<int:order_id>", methods=["POST"])
def complete_order(order_id):
    db=get_db()
    cursor = db.cursor()

    cursor.execute("""
    UPDATE orders SET status = 'completed' WHERE id = %s
    """,(order_id,))

    db.commit()
    return redirect(url_for('dashboard_BEILO'))

#----------------- STORE PRODUCT MANAGEMENT -----------------

#------------------ PRODUCT_DISPLAYING -----------------------

@store_dash.route("/buy/<int:id>", methods=["GET", "POST"])
def buy_product(id):
    db = get_db()
    cursor = db.cursor()

    # -------------- Get product details ---------------
    cursor.execute("SELECT * FROM beilo_products WHERE id = %s", (id,))
    product = cursor.fetchone()

    if not product:
        return "Product not found", 404

    
    return render_template("shop/store/templates/features/request_buy.html", product=product)
#------------------ END SAVING ORDER --------------------


#----------------- IMAGE UPLOAD -----------------
#----------------- IMAGE UPLOAD / PRODUCT MANAGEMENT -----------------
@store_dash.route("/inventory", methods=["GET", "POST"])
def inventory():
    if 'user_id' not in session:
        return redirect(url_for('log_in'))
    db = get_db()
    cursor = db.cursor()

    if request.method == "POST":
        try:
            name = request.form["name"]
            category = request.form["category"]
            price = request.form["price"]
            stock = request.form["stock"]
            branch = request.form["branch"]

            # --- HANDLE IMAGES ---
            file = request.files["image"]
            image_filename = None

#---------------- ensure upload folder exists -------------

            UPLOAD_FOLDER = "static/uploads"
            current_app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                image_filename = filename

            # --- insert into DB ---
                cursor.execute("""
                INSERT INTO beilo_products (name, category, price, stock, branch, image)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (name, category, price, stock, branch, image_filename))
                db.commit()

        except Exception as e:
            print("An err occured while trying to access the Database, please try again later!:", e)
            db.rollback()
        return redirect(url_for('store_dash.inventory'))

        #---------------GET REQUEST-------------------
    cursor.execute("SELECT * FROM beilo_products")
    products = cursor.fetchall()
    return render_template("shop/store/templates/features/inventory.html", products=products)
    


#----------------- ALLOWED IMAGE FORMATS -----------------

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

#----------------- END IMAGE UPLOAD -----------------

#-----------------DELETE PRODUCT-------------------
@store_dash.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(''' DELETE FROM beilo_products WHERE id=%s ''', (id,))
    
    db.commit()

    db.close()

    return redirect(url_for('store_dash.inventory'))


#------------------ END STORE PRODUCT MANAGEMENT -----------------



    
    
#----------------- END STORE DASHBOARD -----------------
