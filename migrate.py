#!/usr/bin/env python3
"""
Migration script to help transition from legacy app.py to modular structure.
"""
import os
import shutil
from pathlib import Path

def migrate():
    """Migrate from legacy structure to modular structure."""
    print("🔄 Starting migration to modular structure...")
    
    # Check if legacy app.py exists
    if os.path.exists("app_legacy.py"):
        print("✅ Found legacy app.py, keeping as app_legacy.py")
    else:
        print("⚠️ No legacy app.py found")
    
    # Check if new structure exists
    if os.path.exists("src/app.py"):
        print("✅ Modular structure already exists")
    else:
        print("❌ Modular structure not found. Please run the setup first.")
        return False
    
    # Create .env file if it doesn't exist
    if not os.path.exists(".env"):
        if os.path.exists(".env.example"):
            shutil.copy(".env.example", ".env")
            print("✅ Created .env from .env.example")
        else:
            print("⚠️ No .env.example found")
    
    # Make main.py executable
    if os.path.exists("main.py"):
        os.chmod("main.py", 0o755)
        print("✅ Made main.py executable")
    
    print("\n🎉 Migration completed!")
    print("\nNext steps:")
    print("1. Copy .env.example to .env and configure your settings")
    print("2. Install dependencies: pip install -r requirements.txt")
    print("3. Run the application: python main.py")
    print("\nLegacy app.py is available as app_legacy.py for reference.")
    
    return True

if __name__ == "__main__":
    migrate()
