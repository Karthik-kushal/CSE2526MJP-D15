#!/usr/bin/env python3
import sqlite3
import os

# Get the project directory
project_dir = r"c:\Users\TANU\OneDrive\Desktop\Majorcode"

print("=" * 60)
print("DATABASE ANALYSIS")
print("=" * 60)

# Check if databases exist
db_files = ["access_control.db", "storage.db"]

for db_file in db_files:
    db_path = os.path.join(project_dir, db_file)
    print(f"\n📊 Checking: {db_file}")
    print("-" * 60)
    
    if os.path.exists(db_path):
        file_size = os.path.getsize(db_path)
        print(f"✅ EXISTS - Size: {file_size} bytes ({file_size/1024:.2f} KB)")
        
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            
            if tables:
                print(f"📋 Tables Found ({len(tables)}):")
                for table in tables:
                    table_name = table[0]
                    
                    # Get row count
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    row_count = cursor.fetchone()[0]
                    
                    # Get column info
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = cursor.fetchall()
                    
                    print(f"\n   • {table_name}")
                    print(f"     Rows: {row_count}")
                    print(f"     Columns: {len(columns)}")
                    print(f"     Column Names: {', '.join([col[1] for col in columns])}")
            else:
                print("⚠️  No tables found")
            
            conn.close()
        except Exception as e:
            print(f"❌ Error reading database: {e}")
    else:
        print(f"❌ DATABASE DOES NOT EXIST (will be created on first use)")

print("\n" + "=" * 60)
print("END OF ANALYSIS")
print("=" * 60)
