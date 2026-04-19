"""
URL configuration for agriculture_system project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from advisory.views import (
    index, farmer_login, farmer_register, farmer_dashboard, 
    farmer_recommendations, farmer_logout, admin_dashboard_view,
    admin_reports_view
)

urlpatterns = [
    path('', index, name='index'),
    path('admin/dashboard/', admin_dashboard_view, name='admin_dashboard_view'),
    path('admin/reports/', admin_reports_view, name='admin_reports_view'),
    path('farmer/login/', farmer_login, name='farmer_login'),
    path('farmer/register/', farmer_register, name='farmer_register'),
    path('farmer/dashboard/', farmer_dashboard, name='farmer_dashboard'),
    path('farmer/recommendations/', farmer_recommendations, name='farmer_recommendations'),
    path('farmer/logout/', farmer_logout, name='farmer_logout'),
    path('admin/', admin.site.urls),
    path('api/advisory/', include('advisory.urls')),
    path('api/crops/', include('crops.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
