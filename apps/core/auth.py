"""Passwordless OIDC authentication backend for iyou_life.

Maps the OIDC `sub` claim directly to `User.username` as a DID string
(`did:key:z6Mk...`).  Accounts are created on first authenticated login
with unusable passwords — password auth is strictly disabled.
"""
from mozilla_django_oidc.auth import OIDCAuthenticationBackend


class PKCEOIDCAuthenticationBackend(OIDCAuthenticationBackend):
    """Sole auth backend.  Sub claim = DID = username."""

    def create_user(self, claims):
        did = claims.get("sub", "")
        username = did
        email = claims.get("email", "")
        first_name = claims.get("given_name", "")
        last_name = claims.get("family_name", "")
        user = self.UserModel.objects.create_user(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
        )
        user.set_unusable_password()
        user.save()
        return user

    def update_user(self, user, claims):
        user.email = claims.get("email", user.email)
        user.first_name = claims.get("given_name", user.first_name)
        user.last_name = claims.get("family_name", user.last_name)
        user.save()
        return user

    def filter_users_by_claims(self, claims):
        did = claims.get("sub", "")
        if not did:
            return self.UserModel.objects.none()
        return self.UserModel.objects.filter(username=did)
