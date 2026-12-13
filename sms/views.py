from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import SendSMSForm
from .models import Message
from .services import SMSService


@login_required
def send_view(request):
    service = SMSService()  # views depend on the service, not on any provider
    if request.method == "POST":
        form = SendSMSForm(request.POST)
        if form.is_valid():
            result = service.send_message(form.cleaned_data["to_number"], form.cleaned_data["body"])
            if result.status == Message.Status.SENT:
                messages.success(request, f"Message sent via {result.provider} (id: {result.provider_message_id}).")
            else:
                messages.error(request, f"Sending failed: {result.error}")
            return redirect("send")
    else:
        form = SendSMSForm()
    return render(request, "sms/send.html", {"form": form, "provider": service.provider_name})


@login_required
def history_view(request):
    return render(request, "sms/history.html", {"items": Message.objects.all()[:200]})


@login_required
@require_POST
def delete_view(request, pk):
    get_object_or_404(Message, pk=pk).delete()
    messages.info(request, "Record deleted.")
    return redirect("history")


def health_view(request):
    """Public endpoint: proves the web container can talk to the database container."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        db_ok, vendor = True, connection.vendor
    except Exception as exc:  # noqa: BLE001
        db_ok, vendor = False, str(exc)
    status = 200 if db_ok else 503
    return JsonResponse(
        {
            "app": "ok",
            "database": "ok" if db_ok else "error",
            "database_vendor": vendor,
            "sms_provider": SMSService().provider_name,
            "messages_in_db": Message.objects.count() if db_ok else None,
        },
        status=status,
    )
