from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", views.home, name="home"),
    path("c/<str:collection>/", views.list_docs, name="list_docs"),
    path("c/<str:collection>/create/", views.create_doc, name="create_doc"),
    path("c/<str:collection>/edit/<int:pk_value>/", views.update_doc, name="update_doc"),
    path("c/<str:collection>/delete/<int:pk_value>/", views.delete_doc, name="delete_doc"),

    path("reports/", views.reports, name="reports"),
]
