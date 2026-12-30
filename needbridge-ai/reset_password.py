"""Forgot password (local project, no email server): python reset_password.py EMAIL NEWPASSWORD"""
import sys
from werkzeug.security import generate_password_hash
from database import db

email, password = sys.argv[1].lower(), sys.argv[2]
if len(password) < 8 or not db.run("SELECT 1 FROM users WHERE email=?", (email,)):
    sys.exit("Unknown email, or password shorter than 8 characters.")
db.run("UPDATE users SET password=? WHERE email=?", (generate_password_hash(password), email))
print("Password updated.")
