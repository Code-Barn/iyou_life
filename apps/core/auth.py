"""Passwordless OIDC authentication backend for iyou_life.

Maps the OIDC `sub` claim directly to `User.username` as a DID string
(`did:key:z6Mk...`).  Accounts are created on first authenticated login
with unusable passwords — password auth is strictly disabled.
"""
import logging

from django.contrib.auth import get_user_model
from mozilla_django_oidc.auth import OIDCAuthenticationBackend

logger = logging.getLogger(__name__)
UserModel = get_user_model()


class PKCEOIDCAuthenticationBackend(OIDCAuthenticationBackend):
    """Sole auth backend. Sub claim = DID = username."""

    def authenticate(self, request, **kwargs):
        """Preserve code_verifier on the backend instance across internal method calls."""
        self._code_verifier = kwargs.get("code_verifier")
        return super().authenticate(request, **kwargs)

    def get_token(self, payload):
        """Inject code_verifier into the back-channel token exchange payload."""
        if hasattr(self, "_code_verifier") and self._code_verifier:
            payload["code_verifier"] = self._code_verifier
            logger.debug("Injected PKCE code_verifier into token exchange payload.")
        return super().get_token(payload)

    def verify_claims(self, claims):
        verified = "sub" in claims
        if not verified:
            logger.warning(f"OIDC claims missing 'sub': {claims}")
        return verified

    def filter_users_by_claims(self, claims):
        sub = claims.get("sub")
        if not sub:
            return UserModel.objects.none()
        return UserModel.objects.filter(username=sub)

    def create_user(self, claims):
        sub = claims.get("sub")
        user = UserModel.objects.create_user(
            username=sub,
            email=claims.get("email", ""),
        )
        user.set_unusable_password()
        user.save()
        logger.info(f"Created new sovereign user via OIDC: {sub}")
        return user

    def update_user(self, user, claims):
        user.email = claims.get("email", user.email)
        user.first_name = claims.get("given_name", user.first_name)
        user.last_name = claims.get("family_name", user.last_name)
        user.save()
        return user
