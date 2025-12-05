# tests.py
import unittest
from datetime import date
from models import Client, hash_password
from storage import InMemoryStorage

class TestClientStorage(unittest.TestCase):
    def setUp(self):
        self.storage = InMemoryStorage()
        self.c1 = Client.create("Nom", "Prenom", "M", date.today(), "a@ex.com", "password1")
        self.storage.add_client(self.c1)

    def test_add_duplicate_email_raises(self):
        c2 = Client.create("X", "Y", "F", date.today(), "a@ex.com", "anotherpwd")
        with self.assertRaises(ValueError):
            self.storage.add_client(c2)

    def test_password_hashing(self):
        self.assertTrue(self.c1.check_password("password1"))
        self.assertFalse(self.c1.check_password("wrong"))

    def test_find_client(self):
        found = self.storage.find_client_by_email("a@ex.com")
        self.assertIsNotNone(found)
        self.assertEqual(found.courriel, "a@ex.com")

if __name__ == "__main__":
    unittest.main()
