from django.test import RequestFactory, TestCase

from apps.core.middleware import GeographicRoutingMiddleware


class GeographicRoutingMiddlewareTest(TestCase):
    """Test geographic subdomain routing."""

    def setUp(self):
        self.factory = RequestFactory()
        self.base_domain = "life.iyou.me"

    def _get_scope(self, host):
        request = self.factory.get("/", HTTP_HOST=host)
        request.geographic_scope = None

        def dummy_response(req):
            return req

        mw = GeographicRoutingMiddleware(dummy_response)
        mw(request)
        return request.geographic_scope

    def test_global_domain(self):
        self.assertIsNone(self._get_scope("life.iyou.me"))

    def test_subdomain_three_levels(self):
        self.assertEqual(self._get_scope("dkc.il.us.life.iyou.me"), "dkc.il.us")

    def test_subdomain_two_levels(self):
        self.assertEqual(self._get_scope("il.us.life.iyou.me"), "il.us")

    def test_subdomain_single_level(self):
        self.assertEqual(self._get_scope("us.life.iyou.me"), "us")

    def test_localhost(self):
        self.assertIsNone(self._get_scope("localhost"))

    def test_127_0_0_1(self):
        self.assertIsNone(self._get_scope("127.0.0.1"))

    def test_unknown_domain(self):
        self.assertIsNone(self._get_scope("example.com"))

    def test_port_stripped(self):
        self.assertEqual(self._get_scope("dkc.il.us.life.iyou.me:8000"), "dkc.il.us")

    def test_empty_scope(self):
        self.assertEqual(self._get_scope("global.life.iyou.me"), "global")
