import pytest
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from apps.documents.models import Document, Category, DocumentPermission


def make_file(name="test.pdf", content=b"PDF content"):
    return SimpleUploadedFile(name, content, content_type="application/pdf")


@pytest.mark.django_db
class TestCategories:
    def test_create_category(self, auth_client):
        url = reverse("category-list")
        response = auth_client.post(url, {"name": "Contracts"})
        assert response.status_code == 201
        assert response.data["name"] == "Contracts"

    def test_list_own_categories_only(self, auth_client, other_auth_client):
        auth_client.post(reverse("category-list"), {"name": "My Category"})
        other_auth_client.post(reverse("category-list"), {"name": "Other Category"})
        response = auth_client.get(reverse("category-list"))
        names = [c["name"] for c in response.data["results"]]
        assert "My Category" in names
        assert "Other Category" not in names


@pytest.mark.django_db
class TestDocuments:
    def test_create_document(self, auth_client):
        url = reverse("document-list")
        data = {
            "title": "My Contract",
            "description": "An important contract",
            "file": make_file(),
            "is_public": False,
        }
        response = auth_client.post(url, data, format="multipart")
        assert response.status_code == 201
        assert response.data["title"] == "My Contract"
        # auto-creates version 1
        doc = Document.objects.get(pk=response.data["id"])
        assert doc.versions.count() == 1
        assert doc.versions.first().version_number == 1

    def test_owner_can_read(self, auth_client, user):
        doc = Document.objects.create(
            title="Doc", file=make_file(), owner=user
        )
        response = auth_client.get(reverse("document-detail", args=[doc.pk]))
        assert response.status_code == 200

    def test_other_user_cannot_read_private(self, other_auth_client, user):
        doc = Document.objects.create(
            title="Private Doc", file=make_file(), owner=user, is_public=False
        )
        response = other_auth_client.get(reverse("document-detail", args=[doc.pk]))
        assert response.status_code == 404

    def test_public_document_readable_by_others(self, other_auth_client, user):
        doc = Document.objects.create(
            title="Public Doc", file=make_file(), owner=user, is_public=True
        )
        response = other_auth_client.get(reverse("document-detail", args=[doc.pk]))
        assert response.status_code == 200

    def test_only_owner_can_delete(self, auth_client, other_auth_client, user):
        doc = Document.objects.create(
            title="Doc", file=make_file(), owner=user
        )
        response = other_auth_client.delete(reverse("document-detail", args=[doc.pk]))
        assert response.status_code in (403, 404)
        response = auth_client.delete(reverse("document-detail", args=[doc.pk]))
        assert response.status_code == 204


@pytest.mark.django_db
class TestVersions:
    def test_upload_new_version(self, auth_client, user):
        doc = Document.objects.create(
            title="Doc", file=make_file(), owner=user
        )
        url = reverse("version-upload", args=[doc.pk])
        response = auth_client.post(
            url, {"file": make_file("v2.pdf"), "notes": "Updated"}, format="multipart"
        )
        assert response.status_code == 201
        assert response.data["version_number"] == 1


@pytest.mark.django_db
class TestPermissions:
    def test_grant_permission(self, auth_client, user, other_user):
        doc = Document.objects.create(
            title="Doc", file=make_file(), owner=user
        )
        url = reverse("permission-list", args=[doc.pk])
        response = auth_client.post(url, {"user": other_user.pk, "level": "read"})
        assert response.status_code == 201

    def test_shared_user_can_read(self, auth_client, other_auth_client, user, other_user):
        doc = Document.objects.create(
            title="Doc", file=make_file(), owner=user, is_public=False
        )
        DocumentPermission.objects.create(
            document=doc, user=other_user,
            level=DocumentPermission.Level.READ, granted_by=user
        )
        response = other_auth_client.get(reverse("document-detail", args=[doc.pk]))
        assert response.status_code == 200

    def test_read_only_user_cannot_delete(self, other_auth_client, user, other_user):
        doc = Document.objects.create(
            title="Doc", file=make_file(), owner=user
        )
        DocumentPermission.objects.create(
            document=doc, user=other_user,
            level=DocumentPermission.Level.READ, granted_by=user
        )
        response = other_auth_client.delete(reverse("document-detail", args=[doc.pk]))
        assert response.status_code == 403
