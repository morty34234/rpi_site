from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from moto.views import page_not_found

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('moto.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = page_not_found

admin.site.site_header = "Панель администрирования"
admin.site.index_title = "Мотостор-Правильный мотоцикл с гарантией дилера"