import sqlite3

conn = sqlite3.connect('storage.db')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM image_metadata')
count = cursor.fetchone()[0]
print(f'Total images in database: {count}')

if count > 0:
    cursor.execute('SELECT image_id, filename, upload_by, upload_date FROM image_metadata LIMIT 5')
    print('\nSample images:')
    for row in cursor.fetchall():
        print(f'  ID: {row[0]}, Filename: {row[1]}, Uploaded by: {row[2]}, Date: {row[3]}')

conn.close()
