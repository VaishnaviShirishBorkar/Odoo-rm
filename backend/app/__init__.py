import sys

# Allow both `app.*` and `backend.app.*` imports to resolve to this package.
sys.modules.setdefault("app", sys.modules[__name__])
