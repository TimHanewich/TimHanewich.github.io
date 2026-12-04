# TimHanewich.github.io
Site available here: [https://timhanewich.github.io](https://timhanewich.github.io)

## Host Locally (testing)
Navigate to `docs` and run this:

```
python -m http.server 8000
```

And it will then be availale at `http://localhost:8000`

## Posting Articles
Write your articles in [posts/content](./posts/content/) as `.md` files with metadata at the top.

To build and publish, first install requirements:

```powershell
python -m pip install -r posts\requirements.txt
```

And then run `build.py`:

```powershell
python posts\build.py
```

## Notable Commits
- `8ac0e3bf4e896491d46588252c433eb565e277c8` - last commit after total revamp (vibe coded)
- `a941692977b8f1b13728aa01d0e4cb7a5eaef4d2` - last commit before adding in My Work @ Microsoft"