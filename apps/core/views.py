import json

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import MemorialClaimForm, MemorialMergeForm, MemorialProfileForm, TributeForm
from .models import MemorialMergeRecord, MemorialProfile, Tribute


def _is_custodian(user, memorial):
    return user.username in (memorial.creator_did, memorial.custodian_did)


def _is_admin(user):
    admin_did = getattr(settings, "ADMIN_DID", "")
    return admin_did and user.username == admin_did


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
    candle_count = memorial.tributes.filter(tribute_type="candle").count()
    is_custodian = (
        request.user.is_authenticated and _is_custodian(request.user, memorial)
    )
    is_admin = request.user.is_authenticated and _is_admin(request.user)
    return render(
        request,
        "core/memorial_detail.html",
        {
            "memorial": memorial,
            "pinned_tributes": pinned,
            "tributes": regular,
            "candle_count": candle_count,
            "is_custodian": is_custodian,
            "is_admin": is_admin,
        },
    )


@login_required
def memorial_create(request):
    if request.method == "POST":
        form = MemorialProfileForm(request.POST)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.creator_did = request.user.username
            photo_hash = request.POST.get("primary_photo_hash", "")
            if photo_hash:
                profile.primary_photo_hash = photo_hash
            scope = getattr(request, "geographic_scope", None)
            if scope:
                profile.geographic_scope = scope
            profile.save()
            return redirect("core:memorial_detail", slug=profile.slug)
    else:
        form = MemorialProfileForm()
    return render(request, "core/memorial_create.html", {"form": form})


@login_required
def memorial_edit(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)
    if not _is_custodian(request.user, memorial):
        raise Http404("Not authorized.")
    if memorial.is_locked:
        return render(
            request,
            "core/memorial_detail.html",
            {
                "memorial": memorial,
                "locked_error": "This memorial is under Commemoration Lock. Biographical facts are frozen.",
                "pinned_tributes": memorial.tributes.filter(is_pinned=True, is_hidden=False),
                "tributes": memorial.tributes.filter(is_pinned=False, is_hidden=False),
                "candle_count": memorial.tributes.filter(tribute_type="candle").count(),
                "is_custodian": True,
                "is_admin": _is_admin(request.user),
            },
        )
    if request.method == "POST":
        form = MemorialProfileForm(request.POST, instance=memorial)
        if form.is_valid():
            form.save()
            return redirect("core:memorial_detail", slug=slug)
    else:
        form = MemorialProfileForm(instance=memorial)
    return render(request, "core/memorial_create.html", {"form": form, "editing": True})


@login_required
def memorial_tribute(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)

    if request.method == "POST":
        content_type = request.content_type or ""
        if "application/json" in content_type:
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                return JsonResponse({"error": "Invalid JSON"}, status=400)
            tribute = Tribute(
                memorial=memorial,
                author_did=request.user.username,
                author_name=data.get("author_name", request.user.username),
                relationship_tag=data.get("relationship_tag", "Friend"),
                tribute_type=data.get("tribute_type", "memory"),
                content=data.get("content", ""),
                media_hash=data.get("media_hash", ""),
                nostr_event_id=data.get("nostr_event_id", ""),
            )
            tribute.save()
            return JsonResponse({"id": str(tribute.id), "status": "created"})
        else:
            form = TributeForm(request.POST)
            if form.is_valid():
                tribute = form.save(commit=False)
                tribute.memorial = memorial
                tribute.author_did = request.user.username
                tribute.media_hash = request.POST.get("media_hash", "")
                tribute.nostr_event_id = request.POST.get("nostr_event_id", "")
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
            "candle_count": memorial.tributes.filter(tribute_type="candle").count(),
            "is_custodian": request.user.is_authenticated
            and _is_custodian(request.user, memorial),
        },
    )


@require_POST
def candle_light(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)

    did = request.user.username if request.user.is_authenticated else "anonymous"
    Tribute.objects.create(
        memorial=memorial,
        author_did=did,
        author_name=request.user.get_full_name() or "Anonymous" if request.user.is_authenticated else "Anonymous",
        tribute_type="candle",
        content="Lit a memorial candle",
    )
    count = memorial.tributes.filter(tribute_type="candle").count()
    return JsonResponse({"candle_count": count})


@login_required
@require_POST
def tribute_toggle_pin(request, tribute_id):
    tribute = get_object_or_404(Tribute, id=tribute_id)
    if not _is_custodian(request.user, tribute.memorial):
        return JsonResponse({"error": "Forbidden"}, status=403)
    tribute.is_pinned = not tribute.is_pinned
    tribute.save(update_fields=["is_pinned"])
    return JsonResponse({"is_pinned": tribute.is_pinned})


@login_required
@require_POST
def tribute_toggle_hide(request, tribute_id):
    tribute = get_object_or_404(Tribute, id=tribute_id)
    if not _is_custodian(request.user, tribute.memorial):
        return JsonResponse({"error": "Forbidden"}, status=403)
    tribute.is_hidden = not tribute.is_hidden
    tribute.save(update_fields=["is_hidden"])
    return JsonResponse({"is_hidden": tribute.is_hidden})


@login_required
@require_POST
def memorial_lock_toggle(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)
    if not (_is_custodian(request.user, memorial) or _is_admin(request.user)):
        return JsonResponse({"error": "Forbidden"}, status=403)

    memorial.is_locked = not memorial.is_locked
    memorial.save(update_fields=["is_locked"])

    action = "locked" if memorial.is_locked else "unlocked"
    Tribute.objects.create(
        memorial=memorial,
        author_did=request.user.username,
        author_name=request.user.get_full_name() or request.user.username,
        tribute_type="condolence",
        content=f"[SYSTEM] Memorial {action} for commemoration preservation by {request.user.username}.",
    )
    return redirect("core:memorial_detail", slug=slug)


@login_required
def memorial_claim(request, slug):
    memorial = get_object_or_404(MemorialProfile, slug=slug)

    if memorial.custodian_did and memorial.custodian_did != request.user.username:
        return render(
            request,
            "core/memorial_claim.html",
            {
                "memorial": memorial,
                "error": "This memorial already has a custodian. Only the existing custodian may manage it.",
            },
        )

    if request.method == "POST":
        form = MemorialClaimForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                memorial.custodian_did = request.user.username
                memorial.custodianship_type = "claimed_family"
                memorial.save()
                Tribute.objects.create(
                    memorial=memorial,
                    author_did=request.user.username,
                    author_name=request.user.get_full_name() or request.user.username,
                    tribute_type="memory",
                    content=(
                        f"[SYSTEM] Custodianship claimed by {request.user.username} "
                        f"as {form.cleaned_data['claimant_relationship']}. "
                        f"Attestation: {form.cleaned_data['attestation_statement']}"
                    ),
                    relationship_tag=form.cleaned_data["claimant_relationship"],
                )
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

    if not _is_custodian(request.user, memorial):
        raise Http404("Not authorized.")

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

            if source.id == memorial.id:
                form.add_error("source_slug", "Cannot merge a memorial into itself.")
                return render(
                    request,
                    "core/memorial_merge.html",
                    {"memorial": memorial, "form": form},
                )

            with transaction.atomic():
                Tribute.objects.filter(memorial=source).update(memorial=memorial)
                MemorialMergeRecord.objects.create(
                    target_memorial=memorial,
                    source_memorial_id=source.id,
                    merged_by_did=request.user.username,
                    reason=form.cleaned_data["reason"],
                )
                tombstone_notice = (
                    f"[TOMBSTONE] This memorial has been merged into "
                    f"'{memorial.slug}' ({memorial.full_name}). "
                    f"All tributes and records have been transferred. "
                    f"Merged by {request.user.username}."
                )
                source.bio_summary = tombstone_notice + "\n\n" + source.bio_summary
                source.is_locked = True
                source.save(update_fields=["bio_summary", "is_locked"])

            return redirect("core:memorial_detail", slug=slug)
    else:
        form = MemorialMergeForm()
    return render(
        request,
        "core/memorial_merge.html",
        {"memorial": memorial, "form": form},
    )
