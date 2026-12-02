"""Fail-closed HTTP readiness requiring connectivity and durable persistence proof."""


def readiness_http_status(report):
    """Return 200 only when database connectivity and restore-backed durability are explicit.

    A successful SELECT 1 proves reachability only. It must never make the
    service ready while durable persistence/restore has not been independently
    verified.
    """
    if not isinstance(report, dict) or report.get("status") != "ok":
        return 503

    if report.get("database_reachable") is not True:
        return 503

    if report.get("storage_persistent") is not True:
        return 503

    if report.get("storage_persistence_verified") is not True:
        return 503

    if report.get("storage_persistence_status") != "VERIFIED":
        return 503

    return 200
