from django.contrib import admin
from .models import Category, Document, DocumentVersion, DocumentPermission


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at")
    search_fields = ("name", "owner__email")


class DocumentVersionInline(admin.TabularInline):
    model = DocumentVersion
    extra = 0
    readonly_fields = ("version_number", "created_by", "created_at")


class DocumentPermissionInline(admin.TabularInline):
    model = DocumentPermission
    extra = 0
    readonly_fields = ("granted_by", "granted_at")


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "category", "is_public", "created_at", "updated_at")
    list_filter = ("is_public", "category")
    search_fields = ("title", "owner__email")
    inlines = [DocumentVersionInline, DocumentPermissionInline]


@admin.register(DocumentVersion)
class DocumentVersionAdmin(admin.ModelAdmin):
    list_display = ("document", "version_number", "created_by", "created_at")
    readonly_fields = ("version_number",)
