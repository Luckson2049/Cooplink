from flask import Blueprint, session, flash, redirect, url_for
import os
from datetime import timedelta

#--------------- SESSION --------------------
sessions = Blueprint("session", __name__)


#-------------- SESSION ENFORCEMENT ---------
@sessions.before_request
def session_enforcement():
    if session.get("user_id") and not session.get("system"):
        session.clear()
        flash("Session expired. Please log in again.")
        return redirect(url_for('login'))

#-------------- END SESSION ENFORCEMENT ---------

#--------------SECURING SCERET KEY--------
sessions.secret_key = os.environ.get("SECRET_KEY")
if not sessions.secret_key:
    raise RuntimeError("SECRET_KEY environment variable not set")

#--------------END SECURING SCERET KEY--------


#------------- END SESSION -------------