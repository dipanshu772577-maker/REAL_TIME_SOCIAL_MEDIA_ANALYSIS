import mysql.connector

connection = mysql.connector.connect(
    host="localhost",
    port=3307,
    user="root",
    password="lucky@772577",
    database="social_media"
)
if connection.is_connected():
    print("MySQL connected successfully!")
connection.close()