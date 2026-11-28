"""Offline readiness tests; no application import, DB access, or writes."""
import unittest

from p0_readiness import readiness_http_status


class TestReadinessRequiresDurablePersistenceProof(unittest.TestCase):
    def test_reachable_database_without_restore_proof_is_not_ready(self):
        report = {
            "status": "ok",
            "database_reachable": True,
            "database_ok": True,
            "storage_persistent": None,
            "storage_persistence_verified": False,
            "storage_persistence_status": "NOT_VERIFIED",
        }
        self.assertEqual(readiness_http_status(report), 503)

    def test_ready_requires_explicit_connectivity_and_durable_restore_proof(self):
        report = {
            "status": "ok",
            "database_reachable": True,
            "database_ok": True,
            "storage_persistent": True,
            "storage_persistence_verified": True,
            "storage_persistence_status": "VERIFIED",
        }
        self.assertEqual(readiness_http_status(report), 200)

    def test_unreachable_database_is_not_ready(self):
        report = {
            "status": "degraded",
            "database_reachable": False,
            "database_ok": False,
            "storage_persistent": True,
            "storage_persistence_verified": True,
            "storage_persistence_status": "VERIFIED",
        }
        self.assertEqual(readiness_http_status(report), 503)

    def test_explicit_unreachable_flag_overrides_legacy_database_ok(self):
        report = {
            "status": "ok",
            "database_reachable": False,
            "database_ok": True,
            "storage_persistent": True,
            "storage_persistence_verified": True,
            "storage_persistence_status": "VERIFIED",
        }
        self.assertEqual(readiness_http_status(report), 503)

    def test_legacy_payload_without_independent_restore_proof_is_not_ready(self):
        report = {
            "status": "ok",
            "database_ok": True,
            "storage_persistent": True,
        }
        self.assertEqual(readiness_http_status(report), 503)

    def test_missing_or_inconsistent_health_fails_closed(self):
        reports = (
            None,
            {},
            {"status": "ok"},
            {"status": "degraded", "database_reachable": True},
            {
                "status": "ok",
                "database_reachable": True,
                "storage_persistent": True,
                "storage_persistence_verified": True,
                "storage_persistence_status": "NOT_VERIFIED",
            },
        )
        for report in reports:
            with self.subTest(report=report):
                self.assertEqual(readiness_http_status(report), 503)

    def test_truthy_strings_do_not_count_as_boolean_proof(self):
        report = {
            "status": "ok",
            "database_reachable": True,
            "storage_persistent": "true",
            "storage_persistence_verified": "true",
            "storage_persistence_status": "VERIFIED",
        }
        self.assertEqual(readiness_http_status(report), 503)


if __name__ == "__main__":
    unittest.main()
