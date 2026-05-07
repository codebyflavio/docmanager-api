from rest_framework import serializers
from .models import Category, Document, DocumentVersion, DocumentPermission


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "created_at")
        read_only_fields = ("id", "created_at")

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        return super().create(validated_data)


class DocumentVersionSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source="created_by.name", read_only=True)

    class Meta:
        model = DocumentVersion
        fields = ("id", "version_number", "file", "notes", "created_by_name", "created_at")
        read_only_fields = ("id", "version_number", "created_by_name", "created_at")


class DocumentPermissionSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.CharField(source="user.name", read_only=True)
    granted_by_name = serializers.CharField(source="granted_by.name", read_only=True)

    class Meta:
        model = DocumentPermission
        fields = ("id", "user", "user_email", "user_name", "level", "granted_by_name", "granted_at")
        read_only_fields = ("id", "user_email", "user_name", "granted_by_name", "granted_at")


class DocumentListSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source="owner.name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    version_count = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = (
            "id", "title", "description", "category", "category_name",
            "owner_name", "is_public", "version_count", "created_at", "updated_at",
        )

    def get_version_count(self, obj):
        return obj.versions.count()


class DocumentDetailSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source="owner.name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    versions = DocumentVersionSerializer(many=True, read_only=True)
    permissions = DocumentPermissionSerializer(many=True, read_only=True)

    class Meta:
        model = Document
        fields = (
            "id", "title", "description", "file", "category", "category_name",
            "owner_name", "is_public", "versions", "permissions", "created_at", "updated_at",
        )
        read_only_fields = ("id", "owner_name", "created_at", "updated_at")

    def create(self, validated_data):
        user = self.context["request"].user
        document = Document.objects.create(owner=user, **validated_data)
        # create initial version
        DocumentVersion.objects.create(
            document=document,
            file=document.file,
            version_number=1,
            notes="Initial version",
            created_by=user,
        )
        return document


class DocumentUploadNewVersionSerializer(serializers.Serializer):
    file = serializers.FileField()
    notes = serializers.CharField(required=False, allow_blank=True)
