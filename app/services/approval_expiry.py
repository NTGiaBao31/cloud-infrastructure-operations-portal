"""Expire pending approval requests even when nobody opens the portal."""

import threading
import time

_LOCK = threading.Lock()
_STARTED = False
INTERVAL_SECONDS = 15


def start_approval_expiry(app):
    """One background loop. Tests call expire_pending() directly."""
    global _STARTED
    if app.config.get("TESTING"):
        return
    with _LOCK:
        if _STARTED:
            return
        _STARTED = True
    threading.Thread(target=_loop, args=(app,), name="approval-expiry", daemon=True).start()


def _loop(app):
    from app.extensions import db
    from app.services.approval import expire_pending

    while True:
        time.sleep(INTERVAL_SECONDS)
        with app.app_context():
            try:
                expire_pending()
            except Exception:
                db.session.rollback()
                app.logger.exception("Approval expiry sweep failed")
