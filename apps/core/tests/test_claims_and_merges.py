from django.contrib.auth.models import User
from django.test import Client, TestCase

from apps.core.models import MemorialMergeRecord, MemorialProfile, Tribute


class KinshipClaimTransitionTest(TestCase):
    """Test unclaimed -> claimed_family state transition and originator preservation."""

    def setUp(self):
        self.client = Client()
        self.creator_did = "did:key:z6Mkclaim_creator"
        self.claimant_did = "did:key:z6Mkclaim_claimant"
        self.creator = User.objects.create_user(username=self.creator_did, email="creator@test.com")
        self.claimant = User.objects.create_user(username=self.claimant_did, email="claimant@test.com")
        self.memorial = MemorialProfile.objects.create(
            slug="claim-transition",
            first_name="Claim",
            last_name="Test",
            creator_did=self.creator_did,
        )

    def test_unclaimed_to_family_claim(self):
        self.client.force_login(self.claimant)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/claim/",
            {
                "claimant_relationship": "Child",
                "attestation_statement": "I am the child of this person.",
                "consent_signature_ack": True,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.memorial.refresh_from_db()
        self.assertEqual(self.memorial.custodian_did, self.claimant_did)
        self.assertEqual(self.memorial.custodianship_type, "claimed_family")
        self.assertEqual(self.memorial.creator_did, self.creator_did)

    def test_originator_preserved_after_claim(self):
        self.client.force_login(self.claimant)
        self.client.post(
            f"/memorial/{self.memorial.slug}/claim/",
            {
                "claimant_relationship": "Spouse",
                "attestation_statement": "I am the spouse.",
                "consent_signature_ack": True,
            },
        )
        self.memorial.refresh_from_db()
        self.assertEqual(self.memorial.creator_did, self.creator_did)
        self.assertNotEqual(self.memorial.creator_did, self.memorial.custodian_did)

    def test_system_tribute_created_on_claim(self):
        self.client.force_login(self.claimant)
        self.client.post(
            f"/memorial/{self.memorial.slug}/claim/",
            {
                "claimant_relationship": "Parent",
                "attestation_statement": "I am the parent.",
                "consent_signature_ack": True,
            },
        )
        system_tribute = self.memorial.tributes.filter(
            content__startswith="[SYSTEM]"
        ).first()
        self.assertIsNotNone(system_tribute)
        self.assertEqual(system_tribute.author_did, self.claimant_did)
        self.assertIn("Custodianship claimed", system_tribute.content)
        self.assertIn("Parent", system_tribute.content)

    def test_claim_without_consent_rejected(self):
        self.client.force_login(self.claimant)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/claim/",
            {
                "claimant_relationship": "Sibling",
                "attestation_statement": "Sibling claim",
                "consent_signature_ack": False,
            },
        )
        self.assertEqual(response.status_code, 200)  # form re-rendered with errors
        self.memorial.refresh_from_db()
        self.assertEqual(self.memorial.custodianship_type, "unclaimed")

    def test_already_claimed_rejected(self):
        self.memorial.custodian_did = "did:key:z6Mkexisting"
        self.memorial.custodianship_type = "claimed_family"
        self.memorial.save()
        self.client.force_login(self.claimant)
        response = self.client.get(f"/memorial/{self.memorial.slug}/claim/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already has a custodian")

    def test_existing_custodian_can_reclaim(self):
        existing_did = "did:key:z6Mkexisting"
        self.memorial.custodian_did = existing_did
        self.memorial.custodianship_type = "claimed_family"
        self.memorial.save()
        existing_user = User.objects.create_user(username=existing_did, email="existing@test.com")
        self.client.force_login(existing_user)
        response = self.client.post(
            f"/memorial/{self.memorial.slug}/claim/",
            {
                "claimant_relationship": "Child",
                "attestation_statement": "Re-asserting claim.",
                "consent_signature_ack": True,
            },
        )
        self.assertEqual(response.status_code, 302)


class AnonymousClaimRedirectsTest(TestCase):
    """Ensure unauthenticated users are gated to login."""

    def setUp(self):
        self.client = Client()
        self.memorial = MemorialProfile.objects.create(
            slug="anon-claim",
            first_name="Anon",
            last_name="Claim",
            creator_did="did:key:z6Mkanon_creator",
        )

    def test_anonymous_claim_redirects_to_auth(self):
        response = self.client.get(f"/memorial/{self.memorial.slug}/claim/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/oidc/", response.url)

    def test_anonymous_claim_post_redirects_to_auth(self):
        response = self.client.post(f"/memorial/{self.memorial.slug}/claim/", {})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/oidc/", response.url)


class MergeReparentsTributesTest(TestCase):
    """Test zero-loss merge: all tributes re-parented, source tombstoned."""

    def setUp(self):
        self.client = Client()
        self.did = "did:key:z6Mkmerge_user"
        self.user = User.objects.create_user(username=self.did, email="merge@test.com")
        self.target = MemorialProfile.objects.create(
            slug="merge-target",
            first_name="Target",
            last_name="Profile",
            creator_did=self.did,
            bio_summary="Target biography.",
        )
        self.source = MemorialProfile.objects.create(
            slug="merge-source",
            first_name="Source",
            last_name="Profile",
            creator_did="did:key:z6Mkother",
            bio_summary="Source biography.",
        )

    def test_merge_reparents_all_tributes(self):
        for i in range(5):
            Tribute.objects.create(
                memorial=self.source,
                author_did=f"did:key:z6Mk{i}",
                author_name=f"User {i}",
                tribute_type="memory",
                content=f"Tribute {i}",
            )
        self.assertEqual(self.source.tributes.count(), 5)
        self.assertEqual(self.target.tributes.count(), 0)

        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.target.slug}/merge/",
            {
                "source_slug": self.source.slug,
                "reason": "Duplicate profiles",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.target.tributes.count(), 5)
        self.assertFalse(Tribute.objects.filter(memorial=self.source).exists())

    def test_merge_record_audit_log(self):
        Tribute.objects.create(
            memorial=self.source,
            author_did="did:key:z6Mkaudit",
            author_name="Audit User",
            tribute_type="condolence",
            content="Rest in peace",
        )
        self.client.force_login(self.user)
        self.client.post(
            f"/memorial/{self.target.slug}/merge/",
            {
                "source_slug": self.source.slug,
                "reason": "Audit trail test",
            },
        )
        record = MemorialMergeRecord.objects.filter(
            target_memorial=self.target,
            source_memorial_id=self.source.id,
        ).first()
        self.assertIsNotNone(record)
        self.assertEqual(record.merged_by_did, self.did)
        self.assertIn("Audit trail test", record.reason)

    def test_source_tombstoned_after_merge(self):
        self.client.force_login(self.user)
        self.client.post(
            f"/memorial/{self.target.slug}/merge/",
            {
                "source_slug": self.source.slug,
                "reason": "Tombstone test",
            },
        )
        self.source.refresh_from_db()
        self.assertTrue(self.source.is_locked)
        self.assertIn("[TOMBSTONE]", self.source.bio_summary)
        self.assertIn(self.target.slug, self.source.bio_summary)

    def test_source_not_deleted_stays_locked(self):
        self.client.force_login(self.user)
        self.client.post(
            f"/memorial/{self.target.slug}/merge/",
            {
                "source_slug": self.source.slug,
                "reason": "Soft archive",
            },
        )
        self.assertTrue(MemorialProfile.objects.filter(slug=self.source.slug).exists())
        self.source.refresh_from_db()
        self.assertTrue(self.source.is_locked)

    def test_merge_self_rejected(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.target.slug}/merge/",
            {
                "source_slug": self.target.slug,
                "reason": "Self merge",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cannot merge a memorial into itself")

    def test_merge_nonexistent_source(self):
        self.client.force_login(self.user)
        response = self.client.post(
            f"/memorial/{self.target.slug}/merge/",
            {
                "source_slug": "nonexistent-slug",
                "reason": "Ghost merge",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Source memorial not found")

    def test_merge_requires_custodian(self):
        other_user = User.objects.create_user(
            username="did:key:z6Mkunauth", email="unauth@test.com"
        )
        self.client.force_login(other_user)
        response = self.client.get(f"/memorial/{self.target.slug}/merge/")
        self.assertEqual(response.status_code, 404)

    def test_originator_preserved_after_merge(self):
        original_creator = self.target.creator_did
        self.client.force_login(self.user)
        self.client.post(
            f"/memorial/{self.target.slug}/merge/",
            {
                "source_slug": self.source.slug,
                "reason": "Preserve originator",
            },
        )
        self.target.refresh_from_db()
        self.assertEqual(self.target.creator_did, original_creator)

    def test_mixed_tribute_types_preserved(self):
        Tribute.objects.create(
            memorial=self.source,
            author_did="did:key:z6Mk1",
            author_name="Memory",
            tribute_type="memory",
            content="A story",
        )
        Tribute.objects.create(
            memorial=self.source,
            author_did="did:key:z6Mk2",
            author_name="Candle",
            tribute_type="candle",
            content="Lit a memorial candle",
        )
        Tribute.objects.create(
            memorial=self.source,
            author_did="did:key:z6Mk3",
            author_name="Photo",
            tribute_type="photo",
            content="Photo tribute",
            media_hash="abc123",
        )
        self.client.force_login(self.user)
        self.client.post(
            f"/memorial/{self.target.slug}/merge/",
            {
                "source_slug": self.source.slug,
                "reason": "Mixed types",
            },
        )
        self.assertEqual(self.target.tributes.count(), 3)
        types = set(self.target.tributes.values_list("tribute_type", flat=True))
        self.assertEqual(types, {"memory", "candle", "photo"})
