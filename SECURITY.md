# Security

## Supported versions

| Version | Gets fixes |
|---|---|
| 2.x | Yes |
| 1.x | No, please move to 2.x |

## What runs, and what it reaches

- The engine draws files on your computer and sends your content nowhere.
- On the first run it unpacks its Python packages from `engine/wheels`, the unchanged files from PyPI, and stops if one does not match `SHA256SUMS`. If numpy, Pillow or lxml are missing, it asks pip for them once. Set `OPALINE_OFFLINE=1` to stop that.
- `connect/any_model.py` sends your brief to the AI service you name, with your own key, read from the environment.
- `research-studio` reads the public web pages you point it at.
- `ooxml-surgeon` asks npm once for two or three named packages when you use its comparison or sequence scripts.

## Report a problem

Please do not open a public issue. Use **Security, Report a vulnerability** on this repository if it is shown, or message the maintainer on [LinkedIn](https://www.linkedin.com/in/aarishbhesania) with the details and a way to repeat it.
