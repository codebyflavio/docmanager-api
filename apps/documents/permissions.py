from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import DocumentPermission


def get_user_permission_level(document, user):
    if document.owner == user:
        return DocumentPermission.Level.ADMIN
    try:
        perm = DocumentPermission.objects.get(document=document, user=user)
        return perm.level
    except DocumentPermission.DoesNotExist:
        return None


class IsDocumentOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class CanReadDocument(BasePermission):
    """Owner, users with any permission level, or public documents."""

    def has_object_permission(self, request, view, obj):
        if obj.owner == request.user:
            return True
        if obj.is_public and request.method in SAFE_METHODS:
            return True
        level = get_user_permission_level(obj, request.user)
        return level is not None


class CanWriteDocument(BasePermission):
    """Owner or users with write/admin permission."""

    def has_object_permission(self, request, view, obj):
        if obj.owner == request.user:
            return True
        level = get_user_permission_level(obj, request.user)
        return level in (DocumentPermission.Level.WRITE, DocumentPermission.Level.ADMIN)


class CanAdminDocument(BasePermission):
    """Only owner or users with admin permission."""

    def has_object_permission(self, request, view, obj):
        if obj.owner == request.user:
            return True
        level = get_user_permission_level(obj, request.user)
        return level == DocumentPermission.Level.ADMIN
