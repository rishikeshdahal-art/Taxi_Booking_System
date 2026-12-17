
import hashlib
import secrets
from database import connect_db

# Enter user details
username = input("Enter username: ")
password = input("Enter password: ")

# Create salt
salt = secrets.token_hex(16)

# Convert password into hash
password_hash = hashlib.pbkdf2_hmac(
    "sha256",
    password.encode(),
    salt.encode(),
    100000
).hex()

# Connect to database
connection = connect_db()

if connection:
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO user (username, password_hash, salt) VALUES (%s, %s, %s)",
        (username, password_hash, salt)
    )

    connection.commit()

    print("User created successfully!")

    cursor.close()
    connection.close()
