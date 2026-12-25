"""آزمون‌های بخش پروژه‌ها: مدل، لوگوی جایگزین، فهرست و فیلتر، صفحهٔ جزئیات، گالری و سئو.

اجرا:   python manage.py test apps.projects
"""
from django.conf import settings
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings

from apps.core.seo import absolute_url
from apps.core.utils.fakes import TempMediaMixin, png_upload
from apps.partners.models import Partner
from apps.projects.models import Project, ProjectCategory, ProjectImage


class ProjectModelTests(TempMediaMixin, TestCase):
    def test_detail_page_needs_a_description_or_a_gallery(self):
        project = Project.objects.create(title="پروژه", slug="p")
        self.assertFalse(project.has_detail)
        project.description = "   \n "
        self.assertFalse(project.has_detail)
        project.description = "شرح پروژه"
        self.assertTrue(project.has_detail)

        gallery_only = Project.objects.create(title="فقط گالری", slug="g")
        ProjectImage.objects.create(project=gallery_only, image=png_upload("one.png"))
        self.assertTrue(gallery_only.has_detail)

    def test_absolute_url(self):
        self.assertEqual(Project(slug="parsian-part").get_absolute_url(), "/projects/parsian-part/")

    def test_logo_comes_from_the_project_first_then_from_the_related_partner(self):
        partner = Partner.objects.create(name="همکار", logo=png_upload("partner.png", size=(300, 100)))
        project = Project.objects.create(title="پروژه", slug="p", partner=partner)
        logo = project.get_logo()
        self.assertEqual(logo["url"], partner.logo.url)
        self.assertTrue(logo["wide"])
        self.assertEqual((logo["width"], logo["height"]), (300, 100))
        self.assertEqual(project.card_image_url, partner.logo.url)

        project.logo = png_upload("own.png", size=(100, 100))
        project.save()
        own = project.get_logo()
        self.assertEqual(own["url"], project.logo.url)
        self.assertFalse(own["wide"])
        self.assertEqual((own["width"], own["height"]), (100, 100))

    def test_card_image_prefers_the_cover_photo(self):
        project = Project.objects.create(title="پروژه", slug="p", logo=png_upload("own.png"))
        self.assertEqual(project.card_image_url, project.logo.url)
        project.cover_image = png_upload("cover.png")
        project.save()
        self.assertEqual(project.card_image_url, project.cover_image.url)

    def test_no_logo_and_no_image_means_nothing_to_show(self):
        project = Project.objects.create(title="پروژه", slug="p")
        self.assertIsNone(project.get_logo())
        self.assertEqual(project.card_image_url, "")
        partner = Partner.objects.create(name="بدون لوگو")
        project.partner = partner
        self.assertIsNone(project.get_logo())

    def test_slug_must_be_unique(self):
        Project.objects.create(title="الف", slug="same")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Project.objects.create(title="ب", slug="same")

    def test_deleting_related_objects_never_deletes_the_project(self):
        category = ProjectCategory.objects.create(title="دسته", slug="cat")
        partner = Partner.objects.create(name="همکار")
        project = Project.objects.create(title="پروژه", slug="p", category=category, partner=partner)
        category.delete()
        partner.delete()
        project.refresh_from_db()
        self.assertIsNone(project.category)
        self.assertIsNone(project.partner)

    def test_deleting_a_project_deletes_its_gallery(self):
        project = Project.objects.create(title="پروژه", slug="p")
        ProjectImage.objects.create(project=project, image=png_upload("one.png"))
        project.delete()
        self.assertEqual(ProjectImage.objects.count(), 0)

    def test_gallery_images_are_ordered_and_have_a_readable_name(self):
        project = Project.objects.create(title="پروژه", slug="p")
        second = ProjectImage.objects.create(project=project, image=png_upload("two.png"), order=2, alt_text="دوم")
        first = ProjectImage.objects.create(project=project, image=png_upload("one.png"), order=1)
        self.assertEqual(list(project.images.all()), [first, second])
        self.assertEqual(str(second), "دوم")
        self.assertEqual(str(first), "تصویر %s" % first.pk)
        self.assertRegex(first.image.name, r"^projects/[0-9a-f]{16}\.png$")


@override_settings(SECURE_SSL_REDIRECT=False)
class ProjectListTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.repair = ProjectCategory.objects.create(title="تعمیرات", slug="repair", order=1)
        cls.washing = ProjectCategory.objects.create(title="شست‌وشو", slug="washing", order=2)
        cls.only_inactive = ProjectCategory.objects.create(title="فقط غیرفعال", slug="only-inactive", order=3)
        cls.unused = ProjectCategory.objects.create(title="بدون پروژه", slug="unused", order=4)
        cls.first = Project.objects.create(title="پروژهٔ اول", slug="first", category=cls.repair, summary="خلاصهٔ اول", order=1)
        cls.second = Project.objects.create(
            title="پروژهٔ دوم", slug="second", category=cls.repair, description="شرح دوم", order=2
        )
        cls.third = Project.objects.create(title="پروژهٔ سوم", slug="third", category=cls.washing, order=3)
        cls.hidden = Project.objects.create(
            title="پروژهٔ پنهان", slug="hidden", category=cls.only_inactive, description="شرح", is_active=False, order=4
        )

    def test_list_shows_only_active_projects_in_order(self):
        response = self.client.get("/projects/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["projects"]), [self.first, self.second, self.third])
        self.assertNotContains(response, "پروژهٔ پنهان")

    def test_filter_buttons_only_for_categories_with_active_projects(self):
        response = self.client.get("/projects/")
        self.assertEqual(list(response.context["categories"]), [self.repair, self.washing])
        for slug in ("repair", "washing"):
            self.assertContains(response, 'data-filter="%s"' % slug)
        for slug in ("only-inactive", "unused"):
            self.assertNotContains(response, 'data-filter="%s"' % slug)
        self.assertContains(response, 'data-cat="repair"')

    def test_only_projects_with_details_are_links(self):
        response = self.client.get("/projects/")
        self.assertContains(response, 'href="/projects/second/"')
        self.assertNotContains(response, 'href="/projects/first/"')
        self.assertNotContains(response, 'href="/projects/third/"')

    def test_summary_is_shown_on_the_card(self):
        self.assertContains(self.client.get("/projects/"), "خلاصهٔ اول")

    def test_empty_state(self):
        Project.objects.all().delete()
        response = self.client.get("/projects/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "پروژه‌ای برای نمایش وجود ندارد")
        self.assertNotContains(response, "data-filter-bar")


@override_settings(SECURE_SSL_REDIRECT=False)
class ProjectDetailTests(TempMediaMixin, TestCase):
    def setUp(self):
        self.category = ProjectCategory.objects.create(title="تعمیرات", slug="repair")
        self.partner = Partner.objects.create(name="همکار", logo=png_upload("partner.png", size=(300, 100)))
        self.project = Project.objects.create(
            title="پروژهٔ نمونه",
            slug="sample",
            category=self.category,
            partner=self.partner,
            summary="خلاصهٔ نمونه",
            description="بند اول\nبند دوم",
            location="بندرعباس",
            period="سال ۱۴۰۳",
            cover_image=png_upload("cover.png"),
        )
        self.first_photo = ProjectImage.objects.create(
            project=self.project, image=png_upload("one.png"), alt_text="نمای کلی", order=1
        )
        self.second_photo = ProjectImage.objects.create(project=self.project, image=png_upload("two.png"), order=2)

    def test_detail_page_content(self):
        response = self.client.get("/projects/sample/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>پروژهٔ نمونه</h1>")
        self.assertContains(response, "<p>بند اول</p>")
        self.assertContains(response, "<p>بند دوم</p>")
        self.assertContains(response, "تعمیرات")
        self.assertContains(response, "بندرعباس")
        self.assertContains(response, "سال ۱۴۰۳")
        self.assertContains(response, 'alt="پروژهٔ نمونه"')  # alt تصویر شاخص

    def test_gallery_images_are_lightbox_links_with_alt_text(self):
        response = self.client.get("/projects/sample/")
        self.assertEqual(len(response.context["gallery"]), 2)
        self.assertContains(response, ' data-lightbox data-alt="', count=2)
        self.assertContains(response, 'alt="نمای کلی"')
        self.assertContains(response, 'href="%s"' % self.first_photo.image.url)
        self.assertContains(response, 'href="%s"' % self.second_photo.image.url)
        self.assertContains(response, 'id="lightbox-template"')
        self.assertContains(response, 'loading="lazy"')

    def test_detail_page_seo_uses_the_cover_photo(self):
        response = self.client.get("/projects/sample/")
        self.assertContains(response, '<link rel="canonical" href="%s/projects/sample/">' % settings.SITE_URL)
        self.assertContains(
            response, '<meta property="og:image" content="%s">' % absolute_url(self.project.cover_image.url)
        )
        self.assertContains(response, '<meta name="description" content="خلاصهٔ نمونه">')

    def test_the_partner_logo_is_used_when_there_is_no_cover_photo(self):
        Project.objects.filter(pk=self.project.pk).update(cover_image="")
        response = self.client.get("/projects/sample/")
        self.assertContains(response, 'class="logo wide"')
        self.assertContains(response, 'src="%s"' % self.partner.logo.url)

    def test_other_projects_are_limited_and_exclude_the_current_one(self):
        for number in range(5):
            Project.objects.create(title="پروژهٔ دیگر %d" % number, slug="other-%d" % number, order=number)
        others = self.client.get("/projects/sample/").context["other_projects"]
        self.assertEqual(len(others), 3)
        self.assertNotIn(self.project, list(others))

    def test_project_without_description_and_gallery_has_no_page(self):
        Project.objects.create(title="بدون شرح", slug="bare", summary="فقط خلاصه")
        response = self.client.get("/projects/bare/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "noindex", status_code=404)

    def test_a_gallery_alone_is_enough_for_a_page(self):
        gallery_only = Project.objects.create(title="فقط گالری", slug="gallery-only")
        ProjectImage.objects.create(project=gallery_only, image=png_upload("one.png"))
        response = self.client.get("/projects/gallery-only/")
        self.assertEqual(response.status_code, 200)
        # alt بدون متن، از عنوان پروژه ساخته می‌شود
        self.assertContains(response, 'alt="فقط گالری"')

    def test_inactive_and_unknown_projects_are_404(self):
        Project.objects.filter(pk=self.project.pk).update(is_active=False)
        for slug in ("sample", "does-not-exist"):
            with self.subTest(slug=slug):
                self.assertEqual(self.client.get("/projects/%s/" % slug).status_code, 404)
