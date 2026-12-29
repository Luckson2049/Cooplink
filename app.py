#Cooplink - Muilti-System Web Platform
#This application handles:
#-user authentication
#Session management
#Multi-system routing (cooplink,beilo)
#Dashboard rendering

#STATUS: MVP (In Development)

from itertools import product
from dotenv import load_dotenv
load_dotenv()
import os
from flask import Flask, render_template
from datetime import timedelta




cooplink = Flask(__name__)


#------------- SECURING SESSION -------------
cooplink.config.update(
SESSION_COOKIE_HTTPONLY = True, # Prevents JavaScript access to session cookies
SESSION_COOKIE_SAMESITE = "Lax", # Mitigates CSRF attacks
SESSION_COOKIE_SECURE = False, # Ensures cookies are only sent over HTTP if set to True
SESSION_COOKIE_NAME = "cooplink_session", #session cookie name
PERMANENT_SESSION_LIFETIME = timedelta(minutes=30) # Session lifetime
)
#------------- END SECURING SESSION -------------

#-------------- SESSION-KEY ---------------------
cooplink.secret_key = os.environ.get("SECRET_KEY")
if not cooplink.secret_key:
    raise RuntimeError("SECRET_KEY environment variable not set")
#-------------- END-SESSION-KEY -----------------

#------------- SESSION LIFETIME -------------
cooplink.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=30)
#------------- END SESSION LIFETIME -------------

#------------------ UPLOAD FOLDER -----------------

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # make sure folder exists

cooplink.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

#----------------- END UPLOAD FOLDER -----------------

#----------------- HOME -----------------
@cooplink.route("/Cooplink")
def home():
	return render_template("home.html")

#----------------- END HOME -----------------

#--------------- REGISTERED ROUTE MODULES ---------------
from routes.auth import auth
from routes.cooplink_dash import cooplink_dash
from routes.session import sessions
from routes.store_dash import store_dash
from routes.store_features import store_features
from routes.database import database
from routes.order_management import manage_order


cooplink.register_blueprint(auth)
cooplink.register_blueprint(store_features)
cooplink.register_blueprint(cooplink_dash)
cooplink.register_blueprint(store_dash)
cooplink.register_blueprint(sessions)
cooplink.register_blueprint(database)
cooplink.register_blueprint(manage_order)






if __name__ == "__main__":
    cooplink.run(host="0.0.0.0", debug=True, port=int(os.environ.get("PORT",5000)))
