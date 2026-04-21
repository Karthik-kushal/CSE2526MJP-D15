import sqlite3

conn = sqlite3.connect('access_control.db')
cursor = conn.cursor()

cursor.execute('SELECT user_id, username, role FROM users WHERE username = "tr1"')
result = cursor.fetchone()
if result:
    print(f'User: {result[1]}, ID: {result[0]}, Role: {result[2]}')
else:
    print('User tr1 not found')

print('\nAll users:')
cursor.execute('SELECT username, role FROM users')
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]}')

conn.close()
