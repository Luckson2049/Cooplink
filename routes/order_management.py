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

manage_order = Blueprint("manage_order", __name__)

#---------------- STORE MANAGEMENT -----------------
@manage_order.route("/orders")
def order_management():
    if 'user_id' not in session:
        return redirect(url_for('auth.log_in'))

    db = get_db()
    cursor=db.cursor()
    
    cursor.execute( """  SELECT 
        orders.order_number,
        beilo_products.name AS product_name,
        orders.phone_number AS phone,
        orders.quantity,
        orders.total AS total,
        orders.status
        FROM orders
        JOIN beilo_products
        ON orders.id = beilo_products.id
        ORDER BY orders.created_at DESC
    
         """)
    processing = cursor.fetchall()


    #----------------- DISPLAYING PROCESSING ORDERS -----------------
    cursor.execute( """ 
    SELECT COUNT(*) AS count
    FROM orders
    WHERE status = 'processing'
    """,)
    processing_orders = cursor.fetchall()

    #------------------ COUNTING-PROCESSING-ORDERS -----------------
    cursor.execute( """
    SELECT COUNT(*) As count
    FROM orders
    WHERE DATE(created_at) = CURRENT_DATE
    """ )
    processing_count = cursor.fetchone()['count'] 
    #------------------ END-PROCESSING-ORDERS-------------------

#------------------ DISPLAYING-COMPLETED-ORDERS -----------------
    cursor.execute( """ 
    SELECT * FROM orders
    WHERE status = 'completed'
    """,)
    completed_orders = cursor.fetchall()

#------------------ COUNTING-COMPLETED-ORDERS -----------------
    cursor.execute( """
    SELECT COUNT(*) As count
    FROM orders
    WHERE status = 'completed'
    """ )
    completed_count = cursor.fetchone()['count']
    #---------------- END COUNTING-COMPLETED-ORDERS -------------

#------------------ DISPLAYING-TRANSIT-ORDERS -----------------
    cursor.execute( """ 
    SELECT * FROM orders
    WHERE status = 'transit'
    """,)
    transit_orders = cursor.fetchall()

    #------------------- COUNTING TRANSIT ORDERS ---------------
    cursor.execute(
        """
SELECT COUNT(*) as count
 FROM orders 
 WHERE status = 'transit' 

""",
    )
    transit_count = cursor.fetchone()['count']

#------------------ DISPLAYING-FLAGGED/HOLD-ORDERS -----------------
    cursor.execute( """ 
    SELECT * FROM orders
    WHERE status = 'flagged'
    """,)
    flagged_orders = cursor.fetchall()

    #------------------- COUNTING-FLAGGED/HOLD-ORDERS ---------------
    cursor.execute(
        """
SELECT COUNT(*) as count
 FROM orders 
 WHERE status = 'flagged' 
""",
    )
    flagged_count = cursor.fetchone()['count']


#------------------ END ORDERS -----------------

    return render_template('shop/store/templates/features/order_management.html',
                            processing=processing, 
                            processing_orders=processing_orders, 
                            processing_count=processing_count, 
                            completed_orders=completed_orders, 
                            completed_count=completed_count, 
                            transit_orders=transit_orders, 
                            transit_count=transit_count, 
                            flagged_orders=flagged_orders,
                            flagged_count=flagged_count)


#----------------- END ORDER CONTROL ---------------




