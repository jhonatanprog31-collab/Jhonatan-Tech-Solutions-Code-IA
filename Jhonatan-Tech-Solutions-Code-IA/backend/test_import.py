import sys
sys.path.insert(0, '.')

try:
    from app.main import app
    print("✓ APP LOADED SUCCESSFULLY")
    print(f"✓ App title: {app.title}")
    print(f"✓ App version: {app.version}")
    print(f"✓ Number of routes: {len(app.routes)}")
    print(f"✓ Routes loaded:")
    for route in app.routes[:10]:
        print(f"  - {route.path}")
except Exception as e:
    print(f"✗ FAILED: {str(e)}")
    import traceback
    traceback.print_exc()
