#!/usr/bin/env python
import sys
import traceback

# Force output to be unbuffered
sys.stdout = open(sys.stdout.fileno(), mode='w', buffering=1)
sys.stderr = open(sys.stderr.fileno(), mode='w', buffering=1)

print("=" * 60, flush=True)
print("DEBUG MODE STARTED", flush=True)
print("=" * 60, flush=True)

print(f"Python version: {sys.version}", flush=True)
print(f"Python executable: {sys.executable}", flush=True)

# Test 1: Import PyQt5
print("\n[1/5] Testing PyQt5 import...", flush=True)
try:
    from PyQt5.QtWidgets import QApplication
    print("✓ PyQt5 imported successfully", flush=True)
except Exception as e:
    print(f"✗ PyQt5 FAILED: {e}", flush=True)
    traceback.print_exc()
    sys.exit(1)

# Test 2: Import db module
print("\n[2/5] Testing db module...", flush=True)
try:
    from db import get_db_connection
    print("✓ db module imported", flush=True)
except Exception as e:
    print(f"✗ db module FAILED: {e}", flush=True)
    traceback.print_exc()
    sys.exit(1)

# Test 3: Test database connection
print("\n[3/5] Testing database connection...", flush=True)
try:
    db = get_db_connection()
    db.close()
    print("✓ Database connection successful", flush=True)
except Exception as e:
    print(f"✗ Database connection FAILED: {e}", flush=True)
    print("Make sure MySQL is running and database 'pos_system' exists", flush=True)
    traceback.print_exc()
    sys.exit(1)

# Test 4: Import other modules
print("\n[4/5] Testing other imports...", flush=True)
try:
    from login import LoginWindow
    from script import IMS
    from report import ReportPage
    from inventory import InventoryPage
    from ingredients import IngredientsPage
    print("✓ All modules imported successfully", flush=True)
except Exception as e:
    print(f"✗ Module import FAILED: {e}", flush=True)
    traceback.print_exc()
    sys.exit(1)

# Test 5: Run actual application
print("\n[5/5] Starting main application...", flush=True)
try:
    exec(open('main.py').read())
except Exception as e:
    print(f"✗ Application FAILED: {e}", flush=True)
    traceback.print_exc()
    sys.exit(1)
