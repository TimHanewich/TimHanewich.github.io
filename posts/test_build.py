from contextlib import redirect_stdout
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.request import urlopen

from build import build, GENERATED_MARKER, POSTS_DIR


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.content = self.root / "content"
        self.content.mkdir()
        self.output = self.root / "docs" / "posts"

    def source(self, name="article.md", metadata=None, body="Article **body**."):
        if metadata is None:
            metadata = "id: article\ntitle: Article\ndescription: A summary"
        path = self.content / name
        path.write_text(f"---\n{metadata}\n---\n\n{body}\n", encoding="utf-8")
        return path

    def build(self):
        with redirect_stdout(StringIO()):
            build(self.content, POSTS_DIR / "template.html", self.output)

    def page(self, slug=""):
        return (self.output / slug / "index.html").read_text(encoding="utf-8")

    def test_renders_article_metadata_and_static_navigation(self):
        self.source(
            metadata='id: article\ntitle: \'AI & "Robots"\'\n'
                     'description: \'<A "summary">\'\ndate: 2026-12-03',
            body='# AI & "Robots"\n\nHello **world**. {{title}}\n\n## Details',
        )
        self.build()
        page = self.page("article")
        self.assertIn('<title>AI &amp; &quot;Robots&quot; | Tim Hanewich</title>', page)
        self.assertIn('content="&lt;A &quot;summary&quot;&gt;"', page)
        self.assertIn('<strong>world</strong>', page)
        self.assertIn('{{title}}', page)
        self.assertEqual(page.count("<h1>"), 1)
        self.assertIn('<h2>Details</h2>', page)
        self.assertIn('datetime="2026-12-03"', page)
        self.assertIn('href="../../style.css"', page)
        self.assertIn('href="../../posts/"', page)
        self.assertIn('href="https://timh.ai/posts/article/"', page)
        self.assertIn('href="article/"', self.page())

    def test_preserves_a_distinct_leading_heading(self):
        self.source(body="# A different heading\n\nText.")
        self.build()
        self.assertIn("<h1>A different heading</h1>", self.page("article"))

    def test_tables_strikethrough_and_youtube_without_affecting_code(self):
        self.source(body=(
            "| A | B |\n| --- | --- |\n| one | ~~two~~ |\n\n"
            "https://youtu.be/4ocy2szvcbM\n\n"
            "https://www.youtube.com/watch?v=4ocy2szvcbM&feature=share\n\n"
            "```text\nhttps://youtu.be/4ocy2szvcbM\n```\n\n"
            "https://youtu.be/invalid"
        ))
        self.build()
        page = self.page("article")
        self.assertIn("<table>", page)
        self.assertIn("<s>two</s>", page)
        self.assertEqual(page.count("<iframe "), 2)
        self.assertIn('src="https://www.youtube.com/embed/4ocy2szvcbM"', page)
        self.assertIn('<code class="language-text">https://youtu.be/4ocy2szvcbM', page)
        self.assertIn("https://youtu.be/invalid", page)

    def test_dates_sort_newest_first(self):
        for slug, extra in (
            ("undated", ""), ("older", "\ndate: 2025-01-01"),
            ("newer", "\ndate: 2026-12-03")
        ):
            self.source(
                f"{slug}.md",
                f"id: {slug}\ntitle: {slug}\ndescription: Summary{extra}",
            )
        self.build()
        index = self.page()
        self.assertLess(index.index('href="newer/"'), index.index('href="older/"'))
        self.assertLess(index.index('href="older/"'), index.index('href="undated/"'))

    def test_legacy_draft_metadata_does_not_skip_or_reject_articles(self):
        for value in ("true", "'true'"):
            with self.subTest(value=value):
                self.source(
                    metadata="id: article\ntitle: Article\ndescription: Summary\n"
                             f"draft: {value}"
                )
                self.build()
                self.assertIn('href="article/"', self.page())
                self.assertIn("<strong>body</strong>", self.page("article"))

    def test_empty_collection_has_a_usable_index(self):
        self.build()
        self.assertIn("No articles published here yet", self.page())
        self.assertIn("https://timhanewich.medium.com/", self.page())

    def test_rebuild_removes_stale_pages_but_preserves_assets_and_manual_pages(self):
        source = self.source()
        self.build()
        article_dir = self.output / "article"
        asset = article_dir / "image.txt"
        asset.write_text("asset", encoding="utf-8")
        manual = self.output / "manual"
        manual.mkdir()
        (manual / "index.html").write_text("handwritten", encoding="utf-8")
        source.unlink()
        self.build()
        self.assertFalse((article_dir / "index.html").exists())
        self.assertEqual(asset.read_text(encoding="utf-8"), "asset")
        self.assertEqual((manual / "index.html").read_text(encoding="utf-8"), "handwritten")
        self.assertIn("No articles published here yet", self.page())

    def test_renaming_removes_previous_generated_page(self):
        self.source()
        self.build()
        self.source(metadata="id: renamed\ntitle: Renamed\ndescription: Summary")
        self.build()
        self.assertFalse((self.output / "article").exists())
        self.assertIn("<h1>Renamed</h1>", self.page("renamed"))

    def test_invalid_metadata_does_not_change_published_files(self):
        self.source()
        self.build()
        before = self.page("article")
        for extra in (
            "id: ../escape\ntitle: Bad\ndescription: Summary",
            "id: con\ntitle: Bad\ndescription: Summary",
            "id: bad\ntitle: Bad",
            "id: bad\ntitle: Bad\ndescription: Summary\ndate: 2026-02-30",
            "[not, a, mapping]",
            "title: [broken",
        ):
            with self.subTest(metadata=extra):
                self.source(metadata=extra)
                with self.assertRaises(ValueError):
                    self.build()
                self.assertEqual(self.page("article"), before)

    def test_duplicate_ids_missing_front_matter_and_empty_body_fail(self):
        source = self.source()
        duplicate = self.source("duplicate.md")
        with self.assertRaisesRegex(ValueError, "duplicate article id"):
            self.build()
        duplicate.unlink()
        source.write_text("No metadata", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "expected YAML"):
            self.build()
        self.source(body="")
        with self.assertRaisesRegex(ValueError, "body is empty"):
            self.build()
        self.assertFalse(self.output.exists())

    def test_refuses_to_overwrite_manual_article_or_index(self):
        self.source()
        self.output.mkdir(parents=True)
        index = self.output / "index.html"
        index.write_text("manual index", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "non-generated page"):
            self.build()
        self.assertFalse((self.output / "article").exists())
        index.write_text(GENERATED_MARKER, encoding="utf-8")
        folder = self.output / "article"
        folder.mkdir()
        (folder / "index.html").write_text("manual article", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "non-generated page"):
            self.build()
        self.assertEqual(index.read_text(encoding="utf-8"), GENERATED_MARKER)

    def test_build_is_deterministic(self):
        self.source()
        self.build()
        before = {p.relative_to(self.output): p.read_bytes()
                  for p in self.output.rglob("*.html")}
        self.build()
        after = {p.relative_to(self.output): p.read_bytes()
                 for p in self.output.rglob("*.html")}
        self.assertEqual(before, after)

    def test_generated_index_and_article_are_served_as_html(self):
        self.source()
        self.build()
        handler = partial(SimpleHTTPRequestHandler, directory=str(self.root / "docs"))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                root = f"http://127.0.0.1:{server.server_port}"
                for path, expected in (
                    ("/posts/", 'href="article/"'),
                    ("/posts/article/", "<strong>body</strong>"),
                ):
                    with urlopen(root + path, timeout=5) as response:
                        self.assertEqual(response.status, 200)
                        self.assertEqual(response.headers.get_content_type(), "text/html")
                        self.assertIn(expected, response.read().decode("utf-8"))
            finally:
                server.shutdown()
                thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
