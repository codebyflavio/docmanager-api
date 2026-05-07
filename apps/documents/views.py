from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.db.models import Q
from drf_spectacular.utils import extend_schema, extend_schema_view

from .models import Category, Document, DocumentVersion, DocumentPermission
from .serializers import (
    CategorySerializer,
    DocumentListSerializer,
    DocumentDetailSerializer,
    DocumentVersionSerializer,
    DocumentPermissionSerializer,
    DocumentUploadNewVersionSerializer,
)
from .permissions import IsDocumentOwner, CanReadDocument, CanWriteDocument, CanAdminDocument


# ── Categories ──────────────────────────────────────────────────────────────

@extend_schema(tags=["Categories"])
class CategoryListCreateView(generics.ListCreateAPIView):
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Category.objects.filter(owner=self.request.user)


@extend_schema(tags=["Categories"])
class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Category.objects.filter(owner=self.request.user)


# ── Documents ────────────────────────────────────────────────────────────────

@extend_schema(tags=["Documents"])
class DocumentListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return DocumentDetailSerializer
        return DocumentListSerializer

    def get_queryset(self):
        user = self.request.user
        return Document.objects.filter(
            Q(owner=user) |
            Q(permissions__user=user) |
            Q(is_public=True)
        ).distinct()


@extend_schema(tags=["Documents"])
class DocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DocumentDetailSerializer

    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH"):
            return [permissions.IsAuthenticated(), CanWriteDocument()]
        if self.request.method == "DELETE":
            return [permissions.IsAuthenticated(), IsDocumentOwner()]
        return [permissions.IsAuthenticated(), CanReadDocument()]

    def get_queryset(self):
        user = self.request.user
        return Document.objects.filter(
            Q(owner=user) |
            Q(permissions__user=user) |
            Q(is_public=True)
        ).distinct()


# ── Versions ─────────────────────────────────────────────────────────────────

@extend_schema(tags=["Versions"])
class DocumentVersionListView(generics.ListAPIView):
    serializer_class = DocumentVersionSerializer
    permission_classes = [permissions.IsAuthenticated, CanReadDocument]

    def get_queryset(self):
        document = get_object_or_404(Document, pk=self.kwargs["document_pk"])
        self.check_object_permissions(self.request, document)
        return document.versions.all()


@extend_schema(tags=["Versions"])
class DocumentUploadVersionView(APIView):
    permission_classes = [permissions.IsAuthenticated, CanWriteDocument]

    def post(self, request, document_pk):
        document = get_object_or_404(Document, pk=document_pk)
        self.check_object_permissions(request, document)

        serializer = DocumentUploadNewVersionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        last_version = document.versions.order_by("-version_number").first()
        next_number = (last_version.version_number + 1) if last_version else 1

        version = DocumentVersion.objects.create(
            document=document,
            file=serializer.validated_data["file"],
            version_number=next_number,
            notes=serializer.validated_data.get("notes", ""),
            created_by=request.user,
        )
        # update document file to latest
        document.file = version.file
        document.save(update_fields=["file", "updated_at"])

        return Response(DocumentVersionSerializer(version).data, status=status.HTTP_201_CREATED)


# ── Permissions ───────────────────────────────────────────────────────────────

@extend_schema(tags=["Permissions"])
class DocumentPermissionListCreateView(generics.ListCreateAPIView):
    serializer_class = DocumentPermissionSerializer
    permission_classes = [permissions.IsAuthenticated, CanAdminDocument]

    def get_document(self):
        document = get_object_or_404(Document, pk=self.kwargs["document_pk"])
        self.check_object_permissions(self.request, document)
        return document

    def get_queryset(self):
        return self.get_document().permissions.all()

    def perform_create(self, serializer):
        document = self.get_document()
        serializer.save(document=document, granted_by=self.request.user)


@extend_schema(tags=["Permissions"])
class DocumentPermissionDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = DocumentPermissionSerializer
    permission_classes = [permissions.IsAuthenticated, CanAdminDocument]

    def get_queryset(self):
        document = get_object_or_404(Document, pk=self.kwargs["document_pk"])
        self.check_object_permissions(self.request, document)
        return document.permissions.all()
