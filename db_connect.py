import mysql.connector

# connect to mysql
con = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Ranju@2006",   # replace with your mysql password
    database="db"
)

cursor = con.cursor()

# query to fetch data
cursor.execute("""
SELECT s.name, s.department, f.amount, f.payment_date
FROM students s
JOIN fee_payments f ON s.student_id = f.student_id;
""")

result = cursor.fetchall()

print("Student Fee Details:\n")
for row in result:
    print("Name:", row[0], "| Dept:", row[1], "| Amount:", row[2], "| Date:", row[3])

con.close()
