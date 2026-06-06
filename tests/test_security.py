import unittest
from backend.security import SecurityManager, security_manager


class SecurityTests(unittest.TestCase):
    def test_encrypt_decrypt_roundtrip(self):
        text = "super_secret"
        encrypted = security_manager.encrypt_data(text)
        self.assertNotEqual(encrypted, text)
        self.assertEqual(security_manager.decrypt_data(encrypted), text)

    def test_hash_and_verify_password(self):
        password = "StrongPass123!"
        hashed = security_manager.hash_password(password)
        self.assertTrue(security_manager.verify_password(hashed, password))
        self.assertFalse(security_manager.verify_password(hashed, "wrongpass"))

    def test_detect_threats_sql_injection(self):
        result = security_manager.detect_threats("DROP TABLE users;")
        self.assertTrue(result['detected'])
        self.assertIn('SQL_INJECTION', result['threat_types'])

    def test_detect_threats_path_traversal(self):
        result = security_manager.detect_threats("../etc/passwd")
        self.assertTrue(result['detected'])
        self.assertIn('PATH_TRAVERSAL', result['threat_types'])

    def test_sandbox_report(self):
        report = security_manager.get_sandbox_report()
        self.assertIn('sandbox_enabled', report)
        self.assertTrue(report['sandbox_enabled'])


if __name__ == '__main__':
    unittest.main()
