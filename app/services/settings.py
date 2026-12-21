from flask import current_app

from app.extensions import db
from app.models import AppSetting, utcnow
from app.services.audit import record

AUTO_REMEDIATION_KEY = "auto_remediation_enabled"


def _stored_flag():
    row = db.session.get(AppSetting, AUTO_REMEDIATION_KEY)
    if row is None:
        return None
    return row.value == "true"


def auto_execution_enabled():
    """Runtime switch if an admin has set one, otherwise the process config."""
    stored = _stored_flag()
    if stored is not None:
        return stored
    return bool(current_app.config.get("AUTO_REMEDIATION_ENABLED"))


def auto_pipeline_enabled():
    """Keep monitoring and incident creation when the portal switch turns auto execution off."""
    if auto_execution_enabled():
        return True
    return _stored_flag() is False and bool(current_app.config.get("AUTO_REMEDIATION_ENABLED"))


def set_auto_remediation_enabled(enabled, user_id=None):
    value = "true" if enabled else "false"
    row = db.session.get(AppSetting, AUTO_REMEDIATION_KEY)
    if row is None:
        row = AppSetting(key=AUTO_REMEDIATION_KEY, value=value, updated_at=utcnow())
        db.session.add(row)
    else:
        row.value = value
        row.updated_at = utcnow()
    db.session.commit()
    record(
        "auto_remediation.toggled",
        "app_setting",
        AUTO_REMEDIATION_KEY,
        {
            "message": (
                "Auto-remediation enabled. LOW actions can run automatically again."
                if enabled
                else "Auto-remediation disabled. Monitoring and incidents continue. LOW actions wait for manual remediation."
            ),
            "enabled": enabled,
            "result": "ENABLED" if enabled else "DISABLED",
        },
        user_id=user_id,
    )
    return enabled
