import sys
sys.path.insert(0, '.')

print("=" * 60)
print("TEST: Application Startup")
print("=" * 60)

try:
    from app.main import app
    print("[OK] APP LOADED SUCCESSFULLY")
    print(f"[OK] Title: {app.title}")
    print(f"[OK] Version: {app.version}")
    print(f"[OK] Total Routes: {len(app.routes)}")
    print("\n[OK] ALL SYSTEMS OPERATIONAL")
    sys.exit(0)
except Exception as e:
    print(f"[FAIL] APP STARTUP FAILED")
    print(f"[FAIL] Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
