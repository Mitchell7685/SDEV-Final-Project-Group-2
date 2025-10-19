from importlib import invalidate_caches
import traceback
import os, sys

# Ensure repo root is on sys.path so we can import vol_app when running from scripts/
repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

try:
    invalidate_caches()
    import vol_app
    print('import-vol_app: OK')
except Exception:
    print('import-vol_app: FAILED')
    traceback.print_exc()

# Note: TemplateSyntaxErrors often show up when rendering templates; here we just ensure import succeeds.
