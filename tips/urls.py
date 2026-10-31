from django.urls import path

from . import views

app_name = "tips"

urlpatterns = [
    path("", views.submit_tip, name="submit_tip"),
    path("received/", views.tip_received, name="tip_received"),
    path("track/", views.check_status, name="check_status"),
    path("inbox/", views.tip_inbox, name="tip_inbox"),
    path("inbox/<uuid:pk>/", views.tip_detail, name="tip_detail"),
]
