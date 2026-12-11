import unittest
from unittest.mock import MagicMock, patch
from urllib.parse import urlparse

from dotenv import dotenv_values
from varsnap import test

from app import serve


class PageCase(unittest.TestCase):
    def setUp(self) -> None:
        serve.app.config['TESTING'] = True
        self.app = serve.app.test_client()

    def test_index_load(self) -> None:
        self.page_test('/', b'Vision Statement')

    def test_about_us_load(self) -> None:
        self.page_test('/about_us', b'About Us')

    def test_capabilities_load(self) -> None:
        self.page_test('/capabilities', b'Capabilities')

    def test_careers_load(self) -> None:
        self.page_test('/careers', b'Careers')

    def test_case_studies_load(self) -> None:
        self.page_test('/case_studies', b'Case Studies')

    def test_contact_load(self) -> None:
        self.page_test('/contact', b'Contact')

    def test_experience_load(self) -> None:
        self.page_test('/experience', b'Experience')

    def test_references_load(self) -> None:
        self.page_test('/references', b'References')

    def test_technology_load(self) -> None:
        self.page_test('/technology', b'Technology')

    def test_robots_load(self) -> None:
        self.page_test('/robots.txt', b'')

    @patch('builtins.open', side_effect=AssertionError('read from disk'))
    def test_text_files_served_from_memory(self, mock_open: MagicMock) -> None:
        self.page_test('/robots.txt', b'')
        self.page_test('/humans.txt', b'albertyw')
        mock_open.assert_not_called()

    def test_security_load(self) -> None:
        self.page_test('/.well-known/security.txt', b'Contact')

    def test_humans_load(self) -> None:
        self.page_test('/humans.txt', b'albertyw')

    def test_health_load(self) -> None:
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/json')
        self.assertEqual(response.get_json(), {'status': 'ok'})

    def test_sitemap_load(self) -> None:
        self.page_test('/sitemap.xml', b'xml')

    def test_not_found(self) -> None:
        response = self.app.get('/asdf')
        self.assertEqual(response.status_code, 404)
        self.assertIn(b'Not Found', response.get_data())

    def page_test(self, path: str, string: bytes) -> None:
        response = self.app.get(path)
        self.assertEqual(response.status_code, 200)
        self.assertIn(string, response.get_data())
        response.close()

    def test_about_us_redirect(self) -> None:
        self.redirect_test('/AboutUs', '/about_us')

    def test_capabilities_redirect(self) -> None:
        self.redirect_test('/Capabilities', '/capabilities')

    def test_careers_redirect(self) -> None:
        self.redirect_test('/Careers', '/careers')

    def test_case_studies_redirect(self) -> None:
        self.redirect_test('/CaseStudies', '/case_studies')

    def test_contact_redirect(self) -> None:
        self.redirect_test('/Contact', '/contact')

    def test_experience_redirect(self) -> None:
        self.redirect_test('/Experience', '/experience')

    def test_references_redirect(self) -> None:
        self.redirect_test('/References', '/references')

    def test_technology_redirect(self) -> None:
        self.redirect_test('/Technology', '/technology')

    def test_home_load(self) -> None:
        self.redirect_test('/home', '/')

    def redirect_test(self, path: str, new_path: str) -> None:
        response = self.app.get(path)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.location).path, new_path)

    def test_404(self) -> None:
        response = self.app.get('/asdf')
        self.assertEqual(response.status_code, 404)


class ValidateDebugCase(unittest.TestCase):
    def test_allows_debug_outside_production(self) -> None:
        self.assertTrue(serve.validate_debug('development', True))

    def test_allows_production_without_debug(self) -> None:
        self.assertFalse(serve.validate_debug('production', False))

    def test_rejects_debug_in_production(self) -> None:
        with self.assertRaises(RuntimeError):
            serve.validate_debug('production', True)


class TestIntegration(unittest.TestCase):
    def test_varsnap(self) -> None:
        config = dotenv_values('.env.production')
        serve.app.config['SERVER_NAME'] = config['SERVER_NAME']
        with serve.app.test_request_context(
            environ_overrides={'wsgi.url_scheme': 'https'},
        ):
            matches, logs = test()
        if matches is None:
            raise unittest.case.SkipTest('No Snaps found')  # pragma: no cover
        self.assertTrue(matches, logs)
