# Page metadata and publishing checks

`python scripts/site_metadata.py` applies the reviewed metadata in `data/page-metadata.json`. `python scripts/site_metadata.py --check` verifies it is synchronized. Existing structured data is preserved; pages without it get a basic WebPage, instructor ProfilePage/Person, or studio WebPage/ExerciseGym. No reviews, awards, schedules or ratings are generated.

Create an instructor or studio page with:

```
python scripts/new_profile.py instructor-name.html /path/to/metadata.json /path/to/reviewed-body.html
```

The JSON requires `kind` (`instructor` or `studio`), `name`, `title`, and `description`. To use an authorized photo already in this repository, also set `image` (absolute site URL), `image_alt`, `width`, and `height`. Leave these fields out when no authorized photo is available. Never substitute another person's photo. The template supplies the shared menu and footer; the metadata command supplies the app banner and social tags.

Add new pages to the instructor/studio directory and sitemap. Use the actual date of a substantive change for `lastmod`; do not refresh unchanged dates on every build. Keep redirects, noindex pages and duplicate `/index.html` out of the sitemap. Privacy and terms copy require their own review and are not managed here.

Run `python scripts/check_site.py` before publishing. It checks metadata consistency, JSON-LD syntax, canonical sitemap URLs, local image references and the shared navigation hooks on the two local guides. Preview new layouts on mobile and desktop. Schema syntax checks do not substitute for reviewing the truth of the content.
