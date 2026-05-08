from django.contrib import admin

from posts.models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("id", "author", "content", "created_at", "updated_at")
    search_fields = ("author__username", "content")
    ordering = ("-created_at",)
    list_filter = ("created_at", "updated_at")
    readonly_fields = ("created_at", "updated_at")
