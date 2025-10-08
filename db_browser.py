#!/usr/bin/env python3
"""
Simple Database Browser - No SQLite3 installation required
"""

import sqlite3
import os
from datetime import datetime

def db_browser():
    db_path = "instance/eduquest_dev.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found at: {db_path}")
        return
    
    print("🔍 DATABASE BROWSER")
    print("=" * 50)
    print(f"📁 Database: {db_path}")
    print(f"📊 Size: {os.path.getsize(db_path)} bytes")
    print(f"🕒 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        while True:
            print("\n" + "="*50)
            print("📋 AVAILABLE COMMANDS:")
            print("1. List all tables")
            print("2. Show table structure")
            print("3. View table data")
            print("4. Count records")
            print("5. Custom SQL query")
            print("6. Exit")
            print("="*50)
            
            choice = input("\nEnter your choice (1-6): ").strip()
            
            if choice == "1":
                print("\n📋 ALL TABLES:")
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                for i, table in enumerate(tables, 1):
                    table_name = table[0]
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    count = cursor.fetchone()[0]
                    print(f"  {i}. {table_name} ({count} records)")
            
            elif choice == "2":
                table_name = input("\nEnter table name: ").strip()
                try:
                    cursor.execute(f"PRAGMA table_info({table_name});")
                    columns = cursor.fetchall()
                    print(f"\n📊 Structure of '{table_name}':")
                    print("-" * 40)
                    for col in columns:
                        print(f"  {col[1]} ({col[2]}) - {'NOT NULL' if col[3] else 'NULL'}")
                except Exception as e:
                    print(f"❌ Error: {e}")
            
            elif choice == "3":
                table_name = input("\nEnter table name: ").strip()
                limit = input("Enter limit (default 10): ").strip() or "10"
                try:
                    cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit};")
                    rows = cursor.fetchall()
                    if rows:
                        print(f"\n📊 Data from '{table_name}' (showing {len(rows)} records):")
                        print("-" * 60)
                        for row in rows:
                            print(f"  {row}")
                    else:
                        print(f"📭 No data found in '{table_name}'")
                except Exception as e:
                    print(f"❌ Error: {e}")
            
            elif choice == "4":
                print("\n📊 RECORD COUNTS:")
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = cursor.fetchall()
                for table in tables:
                    table_name = table[0]
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    count = cursor.fetchone()[0]
                    print(f"  {table_name}: {count} records")
            
            elif choice == "5":
                query = input("\nEnter SQL query: ").strip()
                if query.lower().startswith('select'):
                    try:
                        cursor.execute(query)
                        rows = cursor.fetchall()
                        if rows:
                            print(f"\n📊 Query Results ({len(rows)} rows):")
                            print("-" * 60)
                            for row in rows:
                                print(f"  {row}")
                        else:
                            print("📭 No results found")
                    except Exception as e:
                        print(f"❌ Error: {e}")
                else:
                    print("❌ Only SELECT queries are allowed for safety")
            
            elif choice == "6":
                print("\n👋 Goodbye!")
                break
            
            else:
                print("❌ Invalid choice. Please enter 1-6.")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    db_browser()
