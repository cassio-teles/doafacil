import unittest
from app import create_app

class SecurityConfigTests(unittest.TestCase):
    def test_missing_secret_rejected(self):
        with self.assertRaises(RuntimeError):
            create_app({"TESTING": False, "SECRET_KEY": None})

    def test_security_headers(self):
        app = create_app({"TESTING": True})
        response = app.test_client().get("/health")
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")
        self.assertEqual(response.headers["Referrer-Policy"], "same-origin")

    def test_cookie_configuration(self):
        app = create_app({"TESTING": True})
        self.assertTrue(app.config["SESSION_COOKIE_HTTPONLY"])
        self.assertTrue(app.config["SESSION_COOKIE_SECURE"])
        self.assertEqual(app.config["SESSION_COOKIE_SAMESITE"], "Lax")
