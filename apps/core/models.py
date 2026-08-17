import uuid

from django.db import models


class MemorialProfile(models.Model):
    CUSTODIANSHIP_CHOICES = [
        ("unclaimed", "Unclaimed Community Memorial"),
        ("claimed_family", "Claimed Family Heirloom"),
        ("public_trust", "Public Figure / Wiki Trust"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(unique=True, max_length=120)
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)
    maiden_name = models.CharField(max_length=100, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    passing_date = models.DateField(null=True, blank=True)
    birth_place = models.CharField(max_length=200, blank=True)
    passing_place = models.CharField(max_length=200, blank=True)
    resting_place_name = models.CharField(max_length=255, blank=True)
    resting_place_coordinates = models.CharField(max_length=64, blank=True)
    primary_photo_hash = models.CharField(max_length=64, blank=True)
    bio_summary = models.TextField(blank=True)
    canonical_bio = models.TextField(blank=True)
    creator_did = models.CharField(max_length=128, db_index=True)
    custodian_did = models.CharField(max_length=128, blank=True, null=True, db_index=True)
    custodianship_type = models.CharField(
        max_length=32,
        choices=CUSTODIANSHIP_CHOICES,
        default="unclaimed",
    )
    is_locked = models.BooleanField(default=False)
    geographic_scope = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.slug})"

    @property
    def full_name(self):
        parts = [self.first_name, self.middle_name, self.last_name]
        return " ".join(p for p in parts if p)


class Tribute(models.Model):
    TRIBUTE_TYPE_CHOICES = [
        ("memory", "Memory & Story"),
        ("condolence", "Condolence"),
        ("candle", "Virtual Candle"),
        ("photo", "Archival Photograph"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    memorial = models.ForeignKey(
        MemorialProfile,
        related_name="tributes",
        on_delete=models.CASCADE,
    )
    author_did = models.CharField(max_length=128, db_index=True)
    author_name = models.CharField(max_length=120)
    relationship_tag = models.CharField(max_length=64, default="Friend")
    tribute_type = models.CharField(max_length=32, choices=TRIBUTE_TYPE_CHOICES)
    content = models.TextField()
    media_hash = models.CharField(max_length=64, blank=True)
    nostr_event_id = models.CharField(max_length=64, blank=True)
    is_pinned = models.BooleanField(default=False)
    is_hidden = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_pinned", "-created_at"]

    def __str__(self):
        return f"{self.tribute_type} by {self.author_name} on {self.memorial}"


class MemorialMergeRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    target_memorial = models.ForeignKey(
        MemorialProfile,
        related_name="merged_records",
        on_delete=models.CASCADE,
    )
    source_memorial_id = models.UUIDField()
    merged_by_did = models.CharField(max_length=128)
    reason = models.TextField()
    merged_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Merge {self.source_memorial_id} -> {self.target_memorial}"
