import mysql.connector
from mysql.connector import Error

def connect_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="MyNewPassword@123",
            database="Taxi_Booking_System"
        )
        if connection.is_connected():
            print("my sql connected !!!!!")
            return connection
    except Error as e:
        print("database connection error:", e)
        return None
