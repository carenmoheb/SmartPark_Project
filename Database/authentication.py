import hashlib
import secrets
import hmac
import sqlite3

from Database.repository import execute_query, fetch_one


# Password Hashing
def hash_password(password):
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        600000
    ).hex()

    return salt + ":" + password_hash


# Password Verification
def verify_password(password, stored_password):
    salt, stored_hash = stored_password.split(":")

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        600000
    ).hex()

    return hmac.compare_digest(new_hash, stored_hash)


# Create User Account
def _create_user(name, email, password, role):
    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        raise ValueError("All fields are required")

    if "@" not in email:
        raise ValueError("Invalid email")

    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters"
        )

    if role not in ("Driver", "Admin"):
        raise ValueError("Invalid role")

    try:
        return execute_query("""
            INSERT INTO Users
            (name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (
            name,
            email,
            hash_password(password),
            role
        ))

    except sqlite3.IntegrityError as error:
        raise ValueError("Email already registered") from error


# Driver Registration
def register(name, email, password):
    return _create_user(name, email, password, "Driver")


# Admin Account Setup
# Only called during trusted system setup
def create_admin(name, email, password):
    return _create_user(name, email, password, "Admin")


# User Login
def login(email, password):
    user = fetch_one("""
        SELECT * FROM Users
        WHERE email = ?
    """, (email.strip().lower(),))

    if not user:
        raise ValueError("Invalid email or password")

    if not verify_password(
        password, user["password_hash"]
    ):
        raise ValueError("Invalid email or password")

    user.pop("password_hash")

    return user


# Get User Details
def get_user(user_id):
    return fetch_one("""
        SELECT user_id, name, email, role
        FROM Users
        WHERE user_id = ?
    """, (user_id,))


# Check Admin Role
def is_admin(user_id):
    user = get_user(user_id)

    return user is not None and user["role"] == "Admin"