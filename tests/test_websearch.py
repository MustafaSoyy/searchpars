import io
import unittest
from urllib.parse import urlencode
from unittest.mock import patch

from searchpars.websearch import DuckDuckGoParser, WebSearchProvider, _real_url


class FakeWebProvider(WebSearchProvider):
    def _get(self, url):
        if "wikipedia.org" in url:
            return b'{"query":{"pages":[]}}'
        return b"""
        <div class="result">
          <a class="result__a" href="https://example.com/steve-jobs">Steve Jobs</a>
          <a class="result__snippet">Apple kurucularindan biri.</a>
        </div>
        """


class FakeCurrencyProvider(WebSearchProvider):
    def _get(self, url):
        if "today.xml" in url:
            return b"""<?xml version="1.0" encoding="UTF-8"?>
            <Tarih_Date Tarih="29.07.2026">
              <Currency CurrencyCode="USD">
                <Unit>1</Unit><Isim>ABD DOLARI</Isim>
                <ForexBuying>47.2899</ForexBuying>
                <ForexSelling>47.3751</ForexSelling>
              </Currency>
            </Tarih_Date>"""
        if "wikipedia.org" in url:
            return b'{"query":{"pages":[]}}'
        return b""


class WebSearchTests(unittest.TestCase):
    def test_web_response_size_is_bounded(self):
        provider = WebSearchProvider()
        url = "https://example.com/"
        maximum = 5 * 1024 * 1024
        for size in (0, maximum):
            with self.subTest(size=size):
                with patch("urllib.request.urlopen", return_value=io.BytesIO(b"x" * size)):
                    self.assertEqual(len(provider._get(url)), size)
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b"x" * (maximum + 1))):
            with self.assertRaises(ValueError):
                provider._get(url)

    def test_duckduckgo_html_results_are_parsed(self):
        parser = DuckDuckGoParser()
        parser.feed(
            """
            <div class="result">
              <a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.com%2Fjobs">
                Steve Jobs
              </a>
              <a class="result__snippet">Apple kurucularından biri.</a>
            </div>
            """
        )
        self.assertEqual(parser.links[0][0], "Steve Jobs")
        self.assertEqual(parser.snippets[0], "Apple kurucularından biri.")
        self.assertEqual(_real_url(parser.links[0][1]), "https://example.com/jobs")

    def test_redirect_preserves_encoded_target(self):
        target = "https://example.com/a%2Fb?q=x%26y"
        wrapper = "https://duckduckgo.com/l/?" + urlencode({"uddg": target})
        self.assertEqual(_real_url(wrapper), target)

    def test_ordinary_url_with_uddg_parameter_is_not_rewritten(self):
        target = "https://example.com/?uddg=https%3A%2F%2Fother.example"
        self.assertEqual(_real_url(target), target)

    def test_provider_returns_clickable_web_result(self):
        results = FakeWebProvider().search("Steve Jobs")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].result_type, "web")
        self.assertEqual(results[0].target, "https://example.com/steve-jobs")

    def test_malformed_links_do_not_discard_valid_results(self):
        class MixedProvider(FakeWebProvider):
            def _get(self, url):
                if "wikipedia.org" in url:
                    return super()._get(url)
                return b"""
                <a class="result__a" href="https://[invalid">Bad</a>
                <a class="result__a" href="https://name:secret@example.com/">Credentials</a>
                <a class="result__a" href="https://example.com:bad/">Bad port</a>
                <a class="result__a" href="https://example.com/good">Good</a>
                """
        self.assertEqual([result.target for result in MixedProvider().search("sample")],
                         ["https://example.com/good"])

    def test_currency_query_returns_direct_tcmb_card(self):
        results = FakeCurrencyProvider().search("dolar kuru")
        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0].result_type, "live")
        self.assertIn("47,3751", results[0].title)
        self.assertIn("TCMB", results[0].subtitle)


if __name__ == "__main__":
    unittest.main()
