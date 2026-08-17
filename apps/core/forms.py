from django import forms

from .models import MemorialProfile, Tribute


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
    relationship_proof = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 4}),
        help_text="Describe your relationship and any verifiable details.",
    )


class MemorialMergeForm(forms.Form):
    source_slug = forms.SlugField(
        label="Source memorial slug to merge from",
    )
    reason = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}),
        label="Merge reason",
    )
