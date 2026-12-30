# Your logo and web address

A brand file puts a small tag with your logo in the opening and an end card with your web address after the last scene. Keep the file outside the studio folder, next to your logo, and use it for every reel.

`brand.json`:

```json
{
 "name": "Corner Cafe",
 "logo": "logo.png",
 "link": "cornercafe.com",
 "title": "See the full menu",
 "note": "Open every day except Monday.",
 "color": "#17324d",
 "button": "#f5b72e",
 "seconds": 2.4
}
```

```
python studio.py make script.txt --look class --brand my-brand/brand.json --stills
```

| Setting | What it is |
|---|---|
| `name` | Your name, as people know it. Required. |
| `link` | Your web address, short. Required. |
| `logo` | A picture file, named from the folder of `brand.json`. A see-through or white background works best. Without it, the name is written in letters. |
| `title` | One line over the button. |
| `note` | Small print, such as a disclosure. |
| `color`, `button` | The colour behind the card and the colour of the button. |
| `seconds` | Length of the end card, 1.8 to 5. Longer when the small print is long. |
| `tag` | `false` leaves out the tag in the opening. |
| `tag_seconds` | How long the tag stays in the opening. |

To bring the tag back at an important moment, add `"brand": true` to that scene in `scenes.json`. The file is remembered in `scenes.json` as `"brand"`, so the next `make` uses it too. `"brand": "none"` takes it out.

In a talking reel, add the effects `brand-tag` and `brand-card` to `plan.json` yourself.
