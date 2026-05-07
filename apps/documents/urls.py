from django.urls import path
from .views import (
    CategoryListCreateView,
    CategoryDetailView,
    DocumentListCreateView,
    DocumentDetailView,
    DocumentVersionListView,
    DocumentUploadVersionView,
    DocumentPermissionListCreateView,
    DocumentPermissionDetailView,
)

urlpatterns = [
    # Categories
    path("categories/", CategoryListCreateView.as_view(), name="category-list"),
    path("categories/<int:pk>/", CategoryDetailView.as_view(), name="category-detail"),
    # Documents
    path("documents/", DocumentListCreateView.as_view(), name="document-list"),
    path("documents/<int:pk>/", DocumentDetailView.as_view(), name="document-detail"),
    # Versions
    path("documents/<int:document_pk>/versions/", DocumentVersionListView.as_view(), name="version-list"),
    path("documents/<int:document_pk>/versions/upload/", DocumentUploadVersionView.as_view(), name="version-upload"),
    # Permissions
    path("documents/<int:document_pk>/permissions/", DocumentPermissionListCreateView.as_view(), name="permission-list"),
    path("documents/<int:document_pk>/permissions/<int:pk>/", DocumentPermissionDetailView.as_view(), name="permission-detail"),
]
