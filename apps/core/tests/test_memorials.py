from django.contrib.auth.models import User
from django.test import Client, TestCase

from apps.core.models import MemorialMergeRecord, MemorialProfile, Tribute


class MemorialProfileTest(TestCase):
    """Test memorial profile creation and properties."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK",
            email="creator@test.com",
        )

    def test_create_memorial(self):
        m = MemorialProfile.objects.create(
            slug="john-doe",
            first_name="John",
            last_name="Doe",
            birth_date="1950-01-15",
            passing_date="2023-06-20",
            birth_place="Chicago, IL",
            passing_place="Portland, OR",
            resting_place_name="Rose City Cemetery",
            resting_place_coordinates="45.5152,-122.6784",
            bio_summary="A beloved community member.",
            canonical_bio="John Doe was born in Chicago...",
            creator_did=self.user.username,
            geographic_scope="pdx.or.us",
        )
        self.assertEqual(str(m), "John Doe (john-doe)")
        self.assertEqual(m.full_name, "John Doe")

    def test_full_name_with_middle(self):
        m = MemorialProfile(
            first_name="Jane",
            middle_name="Marie",
            last_name="Smith",
        )
        self.assertEqual(m.full_name, "Jane Marie Smith")

    def test_maiden_name_in_full_name(self):
        m = MemorialProfile(
            first_name="Jane",
            last_name="Doe",
            maiden_name="Jones",
        )
        self.assertNotIn("Jones", m.full_name)  # maiden_name not in full_name property

    def test_slug_unique(self):
        MemorialProfile.objects.create(
            slug="unique-slug",
            first_name="A",
            last_name="B",
            creator_did=self.user.username,
        )
        with self.assertRaises(Exception):
            MemorialProfile.objects.create(
                slug="unique-slug",
                first_name="C",
                last_name="D",
                creator_did=self.user.username,
            )

    def test_default_custodianship(self):
        m = MemorialProfile.objects.create(
            slug="defaults",
            first_name="D",
            last_name="E",
            creator_did=self.user.username,
        )
        self.assertEqual(m.custodianship_type, "unclaimed")
        self.assertFalse(m.is_locked)

    def test_str_representation(self):
        m = MemorialProfile(slug="test-slug", first_name="Alice", last_name="Wong")
        self.assertIn("Alice Wong", str(m))
        self.assertIn("test-slug", str(m))


class TributeTest(TestCase):
    """Test tribute creation and ordering."""

    def setUp(self):
        self.memorial = MemorialProfile.objects.create(
            slug="tribute-test",
            first_name="Bob",
            last_name="Lee",
            creator_did="did:key:z6MkCreator",
        )

    def test_create_tribute(self):
        t = Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:z6MkAuthor",
            author_name="Alice Smith",
            relationship_tag="Friend",
            tribute_type="memory",
            content="Bob was a wonderful friend.",
        )
        self.assertIn("Alice Smith", str(t))

    def test_tribute_ordering_pinned_first(self):
        Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:z6Mk1",
            author_name="A",
            tribute_type="condolence",
            content="Rest in peace",
        )
        t2 = Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:z6Mk2",
            author_name="B",
            tribute_type="candle",
            content="🕯",
            is_pinned=True,
        )
        tributes = list(self.memorial.tributes.all())
        self.assertEqual(tributes[0].id, t2.id)  # pinned first

    def test_hidden_tribute(self):
        t = Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:z6Mk3",
            author_name="C",
            tribute_type="memory",
            content="Hidden content",
            is_hidden=True,
        )
        visible = self.memorial.tributes.filter(is_hidden=False)
        self.assertNotIn(t, visible)

    def test_tribute_count(self):
        for i in range(5):
            Tribute.objects.create(
                memorial=self.memorial,
                author_did=f"did:key:z6Mk{i}",
                author_name=f"User {i}",
                tribute_type="candle",
                content="🕯",
            )
        self.assertEqual(self.memorial.tributes.count(), 5)

    def test_cascade_delete(self):
        Tribute.objects.create(
            memorial=self.memorial,
            author_did="did:key:z6MkDel",
            author_name="Del",
            tribute_type="memory",
            content="Will be deleted",
        )
        self.memorial.delete()
        self.assertEqual(Tribute.objects.count(), 0)


class MemorialMergeRecordTest(TestCase):
    """Test merge history tracking."""

    def setUp(self):
        self.target = MemorialProfile.objects.create(
            slug="target-memorial",
            first_name="Target",
            last_name="Person",
            creator_did="did:key:z6MkCreator",
        )
        self.source = MemorialProfile.objects.create(
            slug="source-memorial",
            first_name="Source",
            last_name="Person",
            creator_did="did:key:z6MkCreator",
        )

    def test_merge_transfers_tributes(self):
        t = Tribute.objects.create(
            memorial=self.source,
            author_did="did:key:z6Mk1",
            author_name="A",
            tribute_type="memory",
            content="Merged tribute",
        )
        t.memorial = self.target
        t.save()
        self.assertEqual(self.target.tributes.count(), 1)

    def test_merge_record_creation(self):
        record = MemorialMergeRecord.objects.create(
            target_memorial=self.target,
            source_memorial_id=self.source.id,
            merged_by_did="did:key:z6MkMod",
            reason="Duplicate profiles",
        )
        self.assertIn("Duplicate profiles", record.reason)
        self.assertEqual(record.target_memorial, self.target)

    def test_source_deleted_after_merge(self):
        MemorialMergeRecord.objects.create(
            target_memorial=self.target,
            source_memorial_id=self.source.id,
            merged_by_did="did:key:z6MkMod",
            reason="Cleanup",
        )
        self.source.delete()
        self.assertFalse(MemorialProfile.objects.filter(slug="source-memorial").exists())

    def test_merged_records_related_name(self):
        record = MemorialMergeRecord.objects.create(
            target_memorial=self.target,
            source_memorial_id=self.source.id,
            merged_by_did="did:key:z6MkMod",
            reason="Test",
        )
        self.assertIn(record, self.target.merged_records.all())


class MemorialViewTest(TestCase):
    """Test memorial views."""

    def setUp(self):
        self.client = Client()
        self.did = "did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK"
        self.user = User.objects.create_user(username=self.did, email="test@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="view-test",
            first_name="View",
            last_name="Test",
            creator_did=self.did,
            bio_summary="Test bio",
        )

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_memorial_detail(self):
        response = self.client.get(f"/memorial/{self.memorial.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "View Test")

    def test_memorial_detail_404(self):
        response = self.client.get("/memorial/nonexistent/")
        self.assertEqual(response.status_code, 404)

    def test_create_requires_auth(self):
        response = self.client.get("/memorial/create/")
        self.assertEqual(response.status_code, 302)

    def test_create_with_auth(self):
        self.client.force_login(self.user)
        response = self.client.get("/memorial/create/")
        self.assertEqual(response.status_code, 200)

    def test_claim_requires_auth(self):
        response = self.client.get(f"/memorial/{self.memorial.slug}/claim/")
        self.assertEqual(response.status_code, 302)

    def test_tribute_requires_auth(self):
        response = self.client.get(f"/memorial/{self.memorial.slug}/tribute/")
        self.assertEqual(response.status_code, 302)

    def test_tribute_post(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/tribute/",
            {
                "author_name": "Test Author",
                "relationship_tag": "Friend",
                "tribute_type": "memory",
                "content": "A wonderful memory",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.memorial.tributes.count(), 1)
