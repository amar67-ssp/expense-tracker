from db import cursor

cursor.execute("SELECT * FROM transactions")

print(cursor.fetchall())