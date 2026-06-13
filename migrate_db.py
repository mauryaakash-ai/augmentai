"""
Database migration script for AugmentAI
Adds missing columns to existing database
"""
import sqlite3
import os

DB_PATH = "augmentation.db"

def migrate():
    """Add preset_name column to augmentation_sessions table if missing."""
    
    if not os.path.exists(DB_PATH):
        print("✓ No existing database found. Will be created on first run.")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if preset_name column exists
    cursor.execute("PRAGMA table_info(augmentation_sessions)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if "preset_name" not in columns:
        print("→ Adding preset_name column...")
        cursor.execute("ALTER TABLE augmentation_sessions ADD COLUMN preset_name VARCHAR(100)")
        conn.commit()
        print("✓ Migration complete!")
    else:
        print("✓ Database already up to date.")
    
    conn.close()

if __name__ == "__main__":
    migrate()
