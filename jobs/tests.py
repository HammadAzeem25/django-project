"""Test suite for the jobs application."""

import shutil
import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Job


def _generate_test_image() -> bytes:
    """Create a simple in-memory image for testing uploads."""
    buffer = BytesIO()
    image = Image.new("RGB", (10, 10), color="white")
    image.save(buffer, format="PNG")
    return buffer.getvalue()


TEMP_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class JobTests(TestCase):
    """Collection of tests for job models and views."""

    @classmethod
    def setUpTestData(cls):
        cls.job = Job.objects.create(
            image=SimpleUploadedFile(
                "test.png", _generate_test_image(), content_type="image/png"
            ),
            title="Test Job",
            summary="A concise summary of the test job.",
            date="2024-01-01",
            hyperlink="https://example.com/jobs/test",
        )

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    def test_job_str_returns_title(self):
        """The string representation of a job should be its title."""

        self.assertEqual(str(self.job), "Test Job")

    def test_home_view_lists_jobs(self):
        """The home view should render and include existing jobs in the context."""

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "jobs/home.html")
        self.assertIn("jobs", response.context)
        self.assertEqual(list(response.context["jobs"]), [self.job])

    def test_detail_view_displays_job(self):
        """The detail view should render the requested job."""

        response = self.client.get(reverse("detail", args=[self.job.id]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "jobs/detail.html")
        self.assertEqual(response.context["job"], self.job)

    def test_detail_view_invalid_job_returns_404(self):
        """Requesting a non-existent job should return a 404 response."""

        response = self.client.get(reverse("detail", args=[self.job.id + 1]))

        self.assertEqual(response.status_code, 404)
