from django.test import TestCase
from django.contrib.auth.models import User


class OIDCAuthBackendTest(TestCase):
    """Test OIDC sub-to-DID mapping and password deprecation."""

    def test_create_user_from_claims(self):
        from apps.core.auth import PKCEOIDCAuthenticationBackend

        backend = PKCEOIDCAuthenticationBackend()
        claims = {
            "sub": "did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK",
            "email": "alice@example.com",
            "given_name": "Alice",
            "family_name": "Smith",
        }
        user = backend.create_user(claims)
        self.assertEqual(user.username, "did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK")
        self.assertEqual(user.email, "alice@example.com")
        self.assertTrue(user.has_usable_password() is False)

    def test_filter_users_by_claims(self):
        from apps.core.auth import PKCEOIDCAuthenticationBackend

        backend = PKCEOIDCAuthenticationBackend()
        did = "did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK"
        User.objects.create_user(username=did, email="test@test.com")
        claims = {"sub": did}
        users = backend.filter_users_by_claims(claims)
        self.assertEqual(users.count(), 1)
        self.assertEqual(users.first().username, did)

    def test_filter_users_empty_sub(self):
        from apps.core.auth import PKCEOIDCAuthenticationBackend

        backend = PKCEOIDCAuthenticationBackend()
        users = backend.filter_users_by_claims({"sub": ""})
        self.assertEqual(users.count(), 0)

    def test_update_user_claims(self):
        from apps.core.auth import PKCEOIDCAuthenticationBackend

        backend = PKCEOIDCAuthenticationBackend()
        did = "did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK"
        user = User.objects.create_user(username=did, email="old@test.com")
        claims = {"email": "new@test.com", "given_name": "Bob", "family_name": "Jones"}
        updated = backend.update_user(user, claims)
        self.assertEqual(updated.email, "new@test.com")
        self.assertEqual(updated.first_name, "Bob")
        self.assertEqual(updated.last_name, "Jones")

    def test_password_always_unusable(self):
        from apps.core.auth import PKCEOIDCAuthenticationBackend

        backend = PKCEOIDCAuthenticationBackend()
        claims = {"sub": "did:key:z6MkpwUnHynFYvLij5WEHbGKZHQbXjAW92cDJoSm8Lo9d4Rw"}
        user = backend.create_user(claims)
        self.assertFalse(user.has_usable_password())
        self.assertEqual(user.set_unusable_password, user.set_unusable_password)  # sanity
