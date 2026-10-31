"""
Views for the confidential tips channel.

Submission is public and requires no account — a source should never have to
register to reach a journalist. The newsroom inbox is restricted to content
creators (journalists/editors/admins).
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .forms import TipForm, TipStatusForm
from .models import Tip


@never_cache
@require_http_methods(["GET", "POST"])
def submit_tip(request):
    """Public confidential tip submission. No login, no IP logging."""
    if request.method == "POST":
        form = TipForm(request.POST, request.FILES)
        if form.is_valid():
            tip = form.save()
            # Keep only the reference code in the session so the confirmation
            # page can show it once. No PII is stored.
            request.session["last_tip_code"] = tip.reference_code
            return redirect("tips:tip_received")
        messages.error(request, "Please fix the highlighted fields and try again.")
    else:
        form = TipForm()
    return render(request, "tips/submit_tip.html", {"form": form})


@never_cache
def tip_received(request):
    """One-time confirmation screen that reveals the tracking code."""
    code = request.session.pop("last_tip_code", None)
    if not code:
        return redirect("tips:submit_tip")
    return render(request, "tips/tip_received.html", {"reference_code": code})


@never_cache
@require_http_methods(["GET", "POST"])
def check_status(request):
    """Let a source track their tip by reference code — no account."""
    tip = None
    not_found = False
    form = TipStatusForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        code = form.cleaned_data["reference_code"]
        tip = Tip.objects.filter(reference_code=code).first()
        not_found = tip is None
    return render(request, "tips/check_status.html", {
        "form": form, "tip": tip, "not_found": not_found,
    })


@login_required
def tip_inbox(request):
    """Newsroom inbox — restricted to content creators."""
    if not request.user.is_content_creator():
        messages.error(request, "You don't have access to the tips inbox.")
        return redirect("articles:home")

    tips = Tip.objects.all()
    status = request.GET.get("status")
    if status:
        tips = tips.filter(status=status)

    paginator = Paginator(tips, 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "tips/inbox.html", {
        "page_obj": page,
        "status_choices": Tip.STATUS_CHOICES,
        "current_status": status,
        "counts": {
            "received": Tip.objects.filter(status="received").count(),
            "investigating": Tip.objects.filter(status="investigating").count(),
        },
    })


@login_required
def tip_detail(request, pk):
    """Review a single tip and update its newsroom status."""
    if not request.user.is_content_creator():
        messages.error(request, "You don't have access to the tips inbox.")
        return redirect("articles:home")

    tip = get_object_or_404(Tip, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status")
        note = request.POST.get("status_note", "").strip()
        valid = dict(Tip.STATUS_CHOICES)
        if new_status in valid:
            tip.status = new_status
            tip.status_note = note
            tip.handled_by = request.user
            tip.save()
            messages.success(request, f"Updated to “{valid[new_status]}”.")
            return redirect("tips:tip_detail", pk=tip.pk)
        messages.error(request, "Invalid status.")
    return render(request, "tips/detail.html", {
        "tip": tip, "status_choices": Tip.STATUS_CHOICES,
    })
