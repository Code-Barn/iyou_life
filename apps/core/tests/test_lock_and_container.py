from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings

from apps.core.models import MemorialProfile


class CustodianCanToggleLockTest(TestCase):
    """Test custodian DID can lock and unlock."""

    def setUp(self):
        self.client = Client()
        self.did = "did:key:z6Mklock_custodian"
        self.user = User.objects.create_user(username=self.did, email="lock@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="lock-test",
            first_name="Lock",
            last_name="Test",
            creator_did=self.did,
        )

    def test_custodian_can_lock(self):
        self.client.force_login(self.user)
        response = self.client.post(f"/memorial/{self.memorial.slug}/lock/")
        self.assertEqual(response.status_code, 302)
        self.memorial.refresh_from_db()
        self.assertTrue(self.memorial.is_locked)

    def test_custodian_can_unlock(self):
        self.memorial.is_locked = True
        self.memorial.save()
        self.client.force_login(self.user)
        response = self.client.post(f"/memorial/{self.memorial.slug}/lock/")
        self.assertEqual(response.status_code, 302)
        self.memorial.refresh_from_db()
        self.assertFalse(self.memorial.is_locked)

    def test_lock_creates_system_tribute(self):
        self.client.force_login(self.user)
        self.client.post(f"/memorial/{self.memorial.slug}/lock/")
        tribute = self.memorial.tributes.filter(content__startswith="[SYSTEM]").first()
        self.assertIsNotNone(tribute)
        self.assertIn("locked", tribute.content)

    def test_unlock_creates_system_tribute(self):
        self.memorial.is_locked = True
        self.memorial.save()
        self.client.force_login(self.user)
        self.client.post(f"/memorial/{self.memorial.slug}/lock/")
        tribute = self.memorial.tributes.filter(content__startswith="[SYSTEM]").last()
        self.assertIsNotNone(tribute)
        self.assertIn("unlocked", tribute.content)

    def test_creator_can_lock(self):
        other_creator = "did:key:z6Mklock_creator2"
        self.memorial.creator_did = other_creator
        self.memorial.save()
        creator = User.objects.create_user(username=other_creator, email="c@test.com")
        self.client.force_login(creator)
        response = self.client.post(f"/memorial/{self.memorial.slug}/lock/")
        self.assertEqual(response.status_code, 302)
        self.memorial.refresh_from_db()
        self.assertTrue(self.memorial.is_locked)


class UnauthorizedUserCannotToggleLockTest(TestCase):
    """Returns 403 when random DID attempts lock toggle."""

    def setUp(self):
        self.client = Client()
        self.creator_did = "did:key:z6Mklock_owner"
        self.other_did = "did:key:z6Mklock_intruder"
        User.objects.create_user(username=self.creator_did, email="owner@test.com")
        self.other = User.objects.create_user(username=self.other_did, email="intruder@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="lock-unauth",
            first_name="Lock",
            last_name="Unauth",
            creator_did=self.creator_did,
        )

    def test_unauthorized_user_rejected(self):
        self.client.force_login(self.other)
        response = self.client.post(f"/memorial/{self.memorial.slug}/lock/")
        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_rejected(self):
        response = self.client.post(f"/memorial/{self.memorial.slug}/lock/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/oidc/", response.url)

    @override_settings(ADMIN_DID="did:key:z6Mklock_intruder")
    def test_admin_can_lock(self):
        self.client.force_login(self.other)
        response = self.client.post(f"/memorial/{self.memorial.slug}/lock/")
        self.assertEqual(response.status_code, 302)
        self.memorial.refresh_from_db()
        self.assertTrue(self.memorial.is_locked)


class LockedProfileRejectsBioEditsTest(TestCase):
    """Asserts POST to edit endpoint is blocked when is_locked=True."""

    def setUp(self):
        self.client = Client()
        self.did = "did:key:z6Mkedit_guard"
        self.user = User.objects.create_user(username=self.did, email="edit@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="edit-guard",
            first_name="Edit",
            last_name="Guard",
            creator_did=self.did,
            bio_summary="Original bio",
        )

    def test_locked_profile_rejects_bio_edit(self):
        self.memorial.is_locked = True
        self.memorial.save()
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/edit/",
            {
                "slug": self.memorial.slug,
                "first_name": "Hacked",
                "last_name": "Name",
                "bio_summary": "Malicious content",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Commemoration Lock")
        self.memorial.refresh_from_db()
        self.assertEqual(self.memorial.bio_summary, "Original bio")

    def test_unlocked_profile_allows_bio_edit(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/edit/",
            {
                "slug": self.memorial.slug,
                "first_name": "Updated",
                "last_name": "Name",
                "bio_summary": "Updated bio",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.memorial.refresh_from_db()
        self.assertEqual(self.memorial.first_name, "Updated")
        self.assertEqual(self.memorial.bio_summary, "Updated bio")

    def test_non_custodian_cannot_edit(self):
        other = User.objects.create_user(username="did:key:z6Mkedit_other", email="other@test.com")
        self.client.force_login(other)
        response = self.client.get(f"/memorial/{self.memorial.slug}/edit/")
        self.assertEqual(response.status_code, 404)


class LockedProfileAcceptsCandlesAndTributesTest(TestCase):
    """Asserts candle and tribute creation succeed while locked."""

    def setUp(self):
        self.client = Client()
        self.did = "did:key:z6Mklocked_streams"
        self.user = User.objects.create_user(username=self.did, email="streams@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="locked-streams",
            first_name="Locked",
            last_name="Streams",
            creator_did=self.did,
            is_locked=True,
        )

    def test_candle_works_when_locked(self):
        response = self.client.post(f"/memorial/{self.memorial.slug}/candle/")
        self.assertEqual(response.status_code, 200)
        import json

        data = json.loads(response.content)
        self.assertEqual(data["candle_count"], 1)

    def test_tribute_works_when_locked(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/tribute/",
            {
                "author_name": "Tribute Author",
                "relationship_tag": "Friend",
                "tribute_type": "memory",
                "content": "A memory shared during lock",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.memorial.tributes.filter(tribute_type="memory").count(), 1)

    def test_tribute_json_works_when_locked(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/tribute/",
            data='{"author_name":"JSON Author","tribute_type":"condolence","content":"Condolence during lock"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.memorial.tributes.filter(tribute_type="condolence").count(), 1)

    def test_detail_page_shows_lock_banner(self):
        response = self.client.get(f"/memorial/{self.memorial.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Commemoration Lock Active")
