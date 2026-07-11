import sys
sys.path.insert(0, '.')

routers_to_test = [
    ('auth_routes', 'app.routers.auth_routes'),
    ('code_generation', 'app.routers.code_generation_routes'),
    ('llm', 'app.routers.llm_routes'),
    ('ide', 'app.routers.ide_routes'),
    ('execution', 'app.routers.execution_routes'),
    ('projects', 'app.routers.projects_management_routes'),
    ('marketplace', 'app.routers.marketplace_routes'),
    ('billing', 'app.routers.billing_routes'),
    ('monitoring', 'app.routers.monitoring_routes'),
    ('admin', 'app.routers.admin'),
]

print("=" * 70)
print("ROUTER IMPORT TEST")
print("=" * 70)

success = 0
failed = 0

for name, module_path in routers_to_test:
    try:
        __import__(module_path)
        print(f"[OK] {name}: {module_path}")
        success += 1
    except Exception as e:
        print(f"[FAIL] {name}: {str(e)[:80]}")
        failed += 1

print("=" * 70)
print(f"Results: {success} OK, {failed} FAILED")
print("=" * 70)
