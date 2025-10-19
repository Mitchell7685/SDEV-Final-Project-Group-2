import importlib, traceback
try:
    importlib.invalidate_caches()
    import vol_app
    print('import-vol_app: OK')
except Exception:
    print('import-vol_app: FAILED')
    traceback.print_exc()
