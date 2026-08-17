import json

from django.contrib.auth.models import User
from django.test import Client, TestCase

from apps.core.models import MemorialProfile, Tribute


class TributeCreationWithMediaHashTest(TestCase):
    """Test photo tribute creation with Blossom SHA-256 hash."""

    def setUp(self):
        self.client = Client()
        self.did = "did:key:z6Mkmedia1"
        self.user = User.objects.create_user(username=self.did, email="media@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="media-test",
            first_name="Media",
            last_name="Test",
            creator_did=self.did,
        )

    def test_tribute_with_media_hash(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/tribute/",
            {
                "author_name": "Photo Contributor",
                "relationship_tag": "Friend",
                "tribute_type": "photo",
                "content": "A cherished memory captured on film",
                "media_hash": "a1b2c3d4e5f6abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
            },
        )
        self.assertEqual(response.status_code, 302)
        tribute = self.memorial.tributes.first()
        self.assertEqual(tribute.tribute_type, "photo")
        self.assertEqual(
            tribute.media_hash,
            "a1b2c3d4e5f6abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
        )

    def test_tribute_json_with_media_hash(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/tribute/",
            data=json.dumps(
                {
                    "author_name": "JSON Contributor",
                    "relationship_tag": "Family",
                    "tribute_type": "photo",
                    "content": "Archival photo from the family album",
                    "media_hash": "deadbeef0123456789abcdef0123456789abcdef0123456789abcdef0123456789",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(data["status"], "created")
        tribute = Tribute.objects.get(id=data["id"])
        self.assertEqual(tribute.media_hash, "deadbeef0123456789abcdef0123456789abcdef0123456789abcdef0123456789")

    def test_tribute_json_nostr_event_id(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/tribute/",
            data=json.dumps(
                {
                    "author_name": "Nostr User",
                    "relationship_tag": "Community",
                    "tribute_type": "memory",
                    "content": "Signed via Nostr bridge",
                    "nostr_event_id": "abc123def456",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        tribute = Tribute.objects.get(id=json.loads(response.content)["id"])
        self.assertEqual(tribute.nostr_event_id, "abc123def456")


class CandleLightEndpointTest(TestCase):
    """Test candle creation and counter increments."""

    def setUp(self):
        self.client = Client()
        self.did = "did:key:z6Mkcandle"
        self.user = User.objects.create_user(username=self.did, email="candle@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="candle-test",
            first_name="Candle",
            last_name="Test",
            creator_did=self.did,
        )

    def test_candle_light_creates_tribute(self):
        self.client.force_login(self.user)
        response = self.client.post(f"/memorial/{self.memorial.slug}/candle/")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(data["candle_count"], 1)
        tribute = self.memorial.tributes.first()
        self.assertEqual(tribute.tribute_type, "candle")
        self.assertEqual(tribute.content, "Lit a memorial candle")

    def test_candle_light_increments_counter(self):
        self.client.force_login(self.user)
        self.client.post(f"/memorial/{self.memorial.slug}/candle/")
        self.client.post(f"/memorial/{self.memorial.slug}/candle/")
        response = self.client.post(f"/memorial/{self.memorial.slug}/candle/")
        data = json.loads(response.content)
        self.assertEqual(data["candle_count"], 3)

    def test_candle_light_anonymous(self):
        response = self.client.post(f"/memorial/{self.memorial.slug}/candle/")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(data["candle_count"], 1)
        tribute = self.memorial.tributes.first()
        self.assertEqual(tribute.author_did, "anonymous")

    def test_candle_light_locked_memorial(self):
        self.memorial.is_locked = True
        self.memorial.save()
        self.client.force_login(self.user)
        response = self.client.post(f"/memorial/{self.memorial.slug}/candle/")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(data["candle_count"], 1)

    def test_candle_count_on_detail(self):
        self.client.force_login(self.user)
        for _ in range(3):
            Tribute.objects.create(
                memorial=self.memorial,
                author_did=self.did,
                author_name="Candle",
                tribute_type="candle",
                content="Lit a memorial candle",
            )
        response = self.client.get(f"/memorial/{self.memorial.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "3")


class TributeFilteringTest(TestCase):
    """Test queryset filtering by tribute type."""

    def setUp(self):
        self.memorial = MemorialProfile.objects.create(
            slug="filter-test",
            first_name="Filter",
            last_name="Test",
            creator_did="did:key:z6Mkfilter",
        )
        self.client = Client()
        Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:1",
            author_name="A",
            tribute_type="memory",
            content="A story",
        )
        Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:2",
            author_name="B",
            tribute_type="condolence",
            content="Rest in peace",
        )
        Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:3",
            author_name="C",
            tribute_type="candle",
            content="Lit a memorial candle",
        )
        Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:4",
            author_name="D",
            tribute_type="photo",
            content="Photo tribute",
            media_hash="abc123",
        )

    def test_all_tributes_visible(self):
        response = self.client.get(f"/memorial/{self.memorial.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.memorial.tributes.filter(is_hidden=False).count(), 4)

    def test_filter_by_memory(self):
        count = self.memorial.tributes.filter(tribute_type="memory").count()
        self.assertEqual(count, 1)

    def test_filter_by_candle(self):
        count = self.memorial.tributes.filter(tribute_type="candle").count()
        self.assertEqual(count, 1)

    def test_filter_by_photo(self):
        count = self.memorial.tributes.filter(tribute_type="photo").count()
        self.assertEqual(count, 1)

    def test_hidden_tribute_excluded(self):
        self.memorial.tributes.filter(tribute_type="condolence").update(is_hidden=True)
        response = self.client.get(f"/memorial/{self.memorial.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.memorial.tributes.filter(is_hidden=False).count(), 3)


class CustodianPinHideAuthorizationTest(TestCase):
    """Ensure only creator/custodian can pin or hide tributes."""

    def setUp(self):
        self.client = Client()
        self.creator_did = "did:key:z6Mkcreator"
        self.other_did = "did:key:z6Mkother"
        self.creator = User.objects.create_user(username=self.creator_did, email="creator@test.com")
        self.other = User.objects.create_user(username=self.other_did, email="other@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="auth-test",
            first_name="Auth",
            last_name="Test",
            creator_did=self.creator_did,
        )
        self.tribute = Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:z6Mkvictim",
            author_name="Victim",
            tribute_type="memory",
            content="Test tribute",
        )

    def test_creator_can_pin(self):
        self.client.force_login(self.creator)
        response = self.client.post(f"/tribute/{self.tribute.id}/pin/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Tribute.objects.get(id=self.tribute.id).is_pinned)

    def test_creator_can_toggle_pin_back(self):
        self.tribute.is_pinned = True
        self.tribute.save()
        self.client.force_login(self.creator)
        response = self.client.post(f"/tribute/{self.tribute.id}/pin/")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Tribute.objects.get(id=self.tribute.id).is_pinned)

    def test_creator_can_hide(self):
        self.client.force_login(self.creator)
        response = self.client.post(f"/tribute/{self.tribute.id}/hide/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Tribute.objects.get(id=self.tribute.id).is_hidden)

    def test_other_user_rejected_pin(self):
        self.client.force_login(self.other)
        response = self.client.post(f"/tribute/{self.tribute.id}/pin/")
        self.assertEqual(response.status_code, 403)

    def test_other_user_rejected_hide(self):
        self.client.force_login(self.other)
        response = self.client.post(f"/tribute/{self.tribute.id}/hide/")
        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_rejected_pin(self):
        response = self.client.post(f"/tribute/{self.tribute.id}/pin/")
        self.assertEqual(response.status_code, 302)

    def test_unauthenticated_rejected_hide(self):
        response = self.client.post(f"/tribute/{self.tribute.id}/hide/")
        self.assertEqual(response.status_code, 302)

    def test_custodian_can_pin(self):
        self.memorial.custodian_did = self.other_did
        self.memorial.save()
        self.client.force_login(self.other)
        response = self.client.post(f"/tribute/{self.tribute.id}/pin/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Tribute.objects.get(id=self.tribute.id).is_pinned)

    def test_get_pin_returns_405(self):
        self.client.force_login(self.creator)
        response = self.client.get(f"/tribute/{self.tribute.id}/pin/")
        self.assertEqual(response.status_code, 405)
