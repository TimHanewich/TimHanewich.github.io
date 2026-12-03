# TimHanewich.github.io
Site available here: [https://timhanewich.github.io](https://timhanewich.github.io)

## Host Locally (testing)
Navigate to `docs` and run this:

```
python -m http.server 8000
```

And it will then be availale at `http://localhost:8000`

## Posting Articles

This uses the same Python build workflow as the Full Stack Flight site. Markdown
sources and the HTML template live outside `docs`; only generated pages are
published to GitHub Pages. The existing homepage and Medium feed are preserved.

### Setup

From the repository root, install the build dependencies:

```powershell
python -m pip install -r posts\requirements.txt
```

### Write

Add a `.md` file directly inside `posts\content\` with YAML metadata:

```markdown
---
id: my-first-article
title: 'My First Article'
description: 'A short summary for the posts index and link previews.'
date: 2026-12-03
---

Your article goes here, in **Markdown**.
```

- `id`, `title`, and `description` are required. The `id` is the permanent URL
  slug; use lowercase letters, numbers, hyphens, or underscores.
- `date` is optional and uses `YYYY-MM-DD`. Dated posts appear newest first;
  undated posts follow in filename order. A future date does not schedule a post.
- Set `draft: true` to exclude an article from both the index and published pages.
  `posts\content\example.md` is an unpublished starter you can copy.
- Tables, strikethrough, code blocks, images, and raw HTML are supported. A YouTube
  watch or share URL on its own line becomes a responsive embedded video.
- Use site-root image paths such as `/images/my-photo.jpg`, or absolute URLs.
  Relative links resolve from the published article URL, not the Markdown folder.
  Raw HTML is trusted author content; do not build untrusted Markdown.

### Build and Publish

From the repository root:

```powershell
python posts\build.py
```

This generates `docs\posts\index.html` and
`docs\posts\<id>\index.html`. For example, `my-first-article` is served at
`https://timh.ai/posts/my-first-article/`. The build removes stale generated pages
for deleted, renamed, or newly drafted articles, but preserves other files.
An empty collection produces an index with a link to Medium.

Preview with the local server described above, then open
`http://localhost:8000/posts/`.

Review and commit both the sources and generated output, then push as usual.
**Run the build after each article or template edit**; there is no automatic
build workflow. Edit `posts\template.html` for the shared page layout or
`docs\posts.css` for article styling, not the generated HTML.

To run the builder tests:

```powershell
python -m unittest discover -s posts -p "test_*.py"
```

## Notable Commits
- `8ac0e3bf4e896491d46588252c433eb565e277c8` - last commit after total revamp (vibe coded)
- `a941692977b8f1b13728aa01d0e4cb7a5eaef4d2` - last commit before adding in My Work @ Microsoft"