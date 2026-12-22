# Your brand

`opaline` is a working example; the samples use it. Copy the folder, change the name and the logo files, and build with your own.

One folder for each brand, named as you want to call it, with `brand.json` and the logo files. Then build with `--brand name`. The logo is placed as supplied, never redrawn.

```json
{"name": "Riverside Museum", "logo": "logo.png", "logo_dark": "logo-white.png",
 "look": "deep teal", "stripe": ["0F4C4C", "D9792B"],
 "confidential": "Internal", "notice": "Text for the control page.", "copyright": "Copyright {year} Riverside Museum."}
```

Only `name` and `logo` are required. Leave `stripe` out for no coloured line. `light` and `dark` can fix the theme colours `accent1` to `accent6`; `scale` makes the logo larger or smaller; `logo_dark` is used on dark pages.
