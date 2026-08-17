from django import forms

from .models import MemorialProfile, Tribute

KINSHIP_RELATIONSHIP_CHOICES = [
    ("Spouse", "Spouse"),
    ("Child", "Child"),
    ("Parent", "Parent"),
    ("Sibling", "Sibling"),
    ("Grandchild", "Grandchild"),
    ("Executor", "Executor / Legal Representative"),
]


class MemorialProfileForm(forms.ModelForm):
    class Meta:
        model = MemorialProfile
        fields = [
            "slug",
            "first_name",
            "middle_name",
            "last_name",
            "maiden_name",
            "birth_date",
            "passing_date",
            "birth_place",
            "passing_place",
            "resting_place_name",
            "resting_place_coordinates",
            "bio_summary",
            "canonical_bio",
        ]


class TributeForm(forms.ModelForm):
    class Meta:
        model = Tribute
        fields = [
            "author_name",
            "relationship_tag",
            "tribute_type",
            "content",
        ]


class MemorialClaimForm(forms.Form):
    claimant_relationship = forms.ChoiceField(
        choices=KINSHIP_RELATIONSHIP_CHOICES,
        label="Your relationship to the deceased",
    )
    attestation_statement = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 4}),
        label="Attestation statement",
        help_text=(
            "Describe your relationship and any verifiable details. "
            "By submitting, you attest under penalty of perjury that this claim is truthful."
        ),
    )
    iyou_name_tree_ref = forms.CharField(
        required=False,
        max_length=255,
        label="iyou_name tree reference (optional)",
        help_text="URL or tree UUID linking to your genealogical record on iyou_name.",
    )
    consent_signature_ack = forms.BooleanField(
        required=True,
        label="I affirm this claim under my sovereign DID identity",
    )


class MemorialMergeForm(forms.Form):
    source_slug = forms.SlugField(
        label="Source memorial slug to merge from",
    )
    reason = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}),
        label="Merge reason / deduplication note",
    )
