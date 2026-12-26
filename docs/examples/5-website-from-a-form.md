# Website from a form

## 1. Look at the two samples

```
python studio.py site build site-kit/example/business.json -o projects/dental-site
python studio.py site build site-kit/example/cafe.json -o projects/cafe-site
```

Open `index.html` in each folder. The first is a made-up dental clinic with an English and a Hindi side and pages that answer one question each. The second is a made-up cafe whose price list comes first. The command also says which parts of the form were empty: photos, reviews and the map link. Empty parts are left out of the page.

## 2. Make your own

```
python studio.py site new -o projects/my-shop.json
```

Fill in the form with facts the owner gave you. Leave empty what you don't know. Never make up prices, reviews or numbers.

- `look`: `calm`, `bold`, `classic`, `fresh` or `night`
- `layout`: `split`, `cover` or `prices`
- `pages`: real questions that customers ask, each answered in the first line
- `hindi`: the same fields in Hindi, for a second side of the site

```
python studio.py site build projects/my-shop.json -o projects/my-shop-site
```

## 3. Check

```
python studio.py sitecheck projects/my-shop-site
```

It checks 14 things that AI assistants and search engines need, and says how to fix each miss. Both samples get 100 of 100. The score says that the site can be read. It does not promise a place in search results or AI answers.

Look at the page on a phone or in a narrow window. Call the phone number that is on it.

## 4. Put it online

The folder holds plain files, so any web host works. Publishing is a step for the owner.
