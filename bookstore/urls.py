"""
URL configuration for bookstore project.
"""

from debug_toolbar.toolbar import debug_toolbar_urls
from django.contrib import admin
from django.urls import include, path, re_path

urlpatterns = [
    path("__debug__/", include(debug_toolbar_urls())),
    path("admin/", admin.site.urls),
    re_path(r"bookstore/(?P<version>v1|v2)/", include("order.urls")),
    re_path(r"bookstore/(?P<version>v1|v2)/", include("product.urls"))
]