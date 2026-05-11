from django.contrib import admin, messages
from django.utils.safestring import mark_safe

from .models import Moto, Category

class AvailabilityFilter(admin.SimpleListFilter):
    title = 'Наличие на складе'
    parameter_name = 'status'

    def lookups(self, request, model_admin):
        return [
            ('present', 'В наличии'),
            ('absent', 'Отсутствует'),
        ]
    def queryset(self, request, queryset):
        if self.value() == 'present':
            return queryset.filter(article__isnull=False)
        elif self.value() == 'absent':
            return queryset.filter(article__isnull=True)


@admin.register(Moto)
class MotoAdmin(admin.ModelAdmin):
    fields = ['title', 'slug', 'content', 'photo','post_photo', 'cat', 'article', 'tags']
    readonly_fields = ['post_photo']
    prepopulated_fields = {"slug": ("title", )}
    filter_horizontal = ['tags']
    list_display = ('title','post_photo', 'time_create', 'is_published', 'cat')
    list_display_links = ('title', )
    ordering = ['time_create', 'title']
    list_editable = ('is_published', )
    list_per_page = 5
    actions = ['set_published', 'set_draft']
    search_fields = ['title__startswith', 'cat__name']
    list_filter = [AvailabilityFilter, 'cat__name', 'is_published']
    save_on_top = True

    @admin.display(description="Изображение ", ordering='content')
    def post_photo(self, moto: Moto):
        if moto.photo:
            return mark_safe(f"<img src='{moto.photo.url}' width = 50 > ")
        return "Без фото"

    @admin.action(description="Опубликовать выбранные записи")
    def set_published(self, request, queryset):
        count = queryset.update(is_published=Moto.Status.PUBLISHED)
        self.message_user(request, f"Изменено {count} записи(ей).")

    @admin.action(description="Снять с публикации выбранные записи")
    def set_draft(self, request, queryset):
        count = queryset.update(is_published=Moto.Status.DRAFT)
        self.message_user(request, f"{count} записи(ей) сняты с публикации!", messages.WARNING)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    list_display_links = ('id', 'name')