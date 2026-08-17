from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import MemorialClaimForm, MemorialMergeForm, MemorialProfileForm, TributeForm
from .models import MemorialMergeRecord, MemorialProfile, Tribute


def home(request):
    scope = getattr(request, "geographic_scope", None)
    memorials = MemorialProfile.objects.all()
    if scope:
        memorials = memorials.filter(geographic_scope=scope)
    recent = memorials[:20]
    return render(request, "core/home.html", {"memorials": recent, "scope": scope})


def memorial_detail(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)
    tributes = memorial.tributes.filter(is_hidden=False)
    pinned = tributes.filter(is_pinned=True)
    regular = tributes.filter(is_pinned=False)
    return render(
        request,
        "core/memorial_detail.html",
        {
            "memorial": memorial,
            "pinned_tributes": pinned,
            "tributes": regular,
        },
    )


@login_required
def memorial_create(request):
    if request.method == "POST":
        form = MemorialProfileForm(request.POST)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.creator_did = request.user.username
            scope = getattr(request, "geographic_scope", None)
            if scope:
                profile.geographic_scope = scope
            profile.save()
            return redirect("core:memorial_detail", slug=profile.slug)
    else:
        form = MemorialProfileForm()
    return render(request, "core/memorial_create.html", {"form": form})


@login_required
def memorial_tribute(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)
    if memorial.is_locked:
        raise Http404("This memorial is locked.")
    if request.method == "POST":
        form = TributeForm(request.POST)
        if form.is_valid():
            tribute = form.save(commit=False)
            tribute.memorial = memorial
            tribute.author_did = request.user.username
            tribute.save()
            return redirect("core:memorial_detail", slug=slug)
    else:
        form = TributeForm()
    return render(
        request,
        "core/memorial_detail.html",
        {
            "memorial": memorial,
            "tribute_form": form,
            "tributes": memorial.tributes.filter(is_hidden=False),
        },
    )


@login_required
def memorial_claim(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)
    if request.method == "POST":
        form = MemorialClaimForm(request.POST)
        if form.is_valid():
            memorial.custodian_did = request.user.username
            memorial.custodianship_type = "claimed_family"
            memorial.save()
            return redirect("core:memorial_detail", slug=slug)
    else:
        form = MemorialClaimForm()
    return render(
        request,
        "core/memorial_claim.html",
        {"memorial": memorial, "form": form},
    )


@login_required
def memorial_merge(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)
    if request.method == "POST":
        form = MemorialMergeForm(request.POST)
        if form.is_valid():
            source_slug = form.cleaned_data["source_slug"]
            try:
                source = MemorialProfile.objects.get(slug=source_slug)
            except MemorialProfile.DoesNotExist:
                form.add_error("source_slug", "Source memorial not found.")
                return render(
                    request,
                    "core/memorial_merge.html",
                    {"memorial": memorial, "form": form},
                )
            Tribute.objects.filter(memorial=source).update(memorial=memorial)
            MemorialMergeRecord.objects.create(
                target_memorial=memorial,
                source_memorial_id=source.id,
                merged_by_did=request.user.username,
                reason=form.cleaned_data["reason"],
            )
            source.delete()
            return redirect("core:memorial_detail", slug=slug)
    else:
        form = MemorialMergeForm()
    return render(
        request,
        "core/memorial_merge.html",
        {"memorial": memorial, "form": form},
    )
