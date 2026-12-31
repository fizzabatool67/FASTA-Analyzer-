"""auth.py - a simple login check for the class demo.

Passwords are never stored as plain text: we store their SHA-256 hash and
compare hashes. (A real product would use a database, salted hashes and HTTPS.
This is enough to show the idea in a class project.)

Demo accounts:
    username: demo      password: dna2026   (or just click "Open demo account")
    username: student   password: mpl2026
    username: teacher   password: viva2026
"""

import hashlib
import hmac

# username -> SHA-256 hash of that user's password
USERS = {
    "demo": "c17c7a7cfdb422fc4c01166c9363cd1349f64ac170496cae97b7cb9812414c6b",
    "student": "aed47bed6fbd8c686d2fdb16cbf878529f67f0be953fc11c1226b182684585d5",
    "teacher": "607e635aa1d4c6efa2d41cd65ab15806d5205df5783b17dd678b6d55042632ba",
}
DEMO_USER = "demo"                 # the account behind the "Open demo account" button


def hash_password(password):
    """Turn a password into its SHA-256 hash (64 hex characters)."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def check_login(username, password):
    """Return (ok, message). ok is True only if the username exists and the password matches."""
    username = username.strip().lower()
    if username == "" or password == "":
        return False, "Please enter both username and password."
    stored_hash = USERS.get(username)
    if stored_hash is None or not hmac.compare_digest(stored_hash, hash_password(password)):
        return False, "Wrong username or password."             # same message: do not reveal which
    return True, f"Welcome, {username}!"
