# Map tiles

Builds Representable's own PMTiles so we can move off Mapbox a layer at a time.
This is a test, kept apart from the app. **The app does not use these files**; it loads
everything from Mapbox. `app-wiring.patch` holds the changes that make it use them.

## Build the census layers

You need [uv](https://docs.astral.sh/uv/), [tippecanoe](https://github.com/felt/tippecanoe)
2.17 or newer, and a free [Census API key](https://api.census.gov/data/key_signup.html).

```bash
cd tiles
cp -n .env.example .env   # then set CENSUS_API_KEY
uv run build_census.py de          # one or more states
uv run build_census.py --all       # every state, DC and Puerto Rico
uv run build_census.py ny --unit bg
```

Output is `out/{state}block20.pmtiles` and `out/{state}bg20.pmtiles`. Downloads are kept
in `data/`, so delete that folder to fetch them again. Neither folder is committed.

Each feature has `GEOID`, `GEOID20`, `GEOCODE` (all the same ID), `tot`, `whi_alo`,
`bla_alo`, `nat_alo`, `asi_alo`, `pci_alo`, `sor_alo` and `Htot`. These are the fields
the map code reads. The Mapbox tilesets carry more (voting-age and non-Hispanic counts,
land and water area); add them in `build_census.py` if something starts to need them.

## Try them in the app

The patch is made against the map code on `refactor`, including changes that were not yet
committed when this was written. It applies once those are in the checkout.

From the repository root:

```bash
git apply tiles/app-wiring.patch
docker compose exec frontend npm install pmtiles
docker compose restart frontend
```

Then set `TILES_URL=http://localhost:8001` and `TILES_STATES=de` (comma-separated) in
`local.env`, run `docker compose up -d app`, start Django again, and leave
`uv run serve.py` running in `tiles/`.

To undo it, run `git apply -R tiles/app-wiring.patch`,
`docker compose exec frontend npm uninstall pmtiles`, restart `frontend`, and remove the
two settings. If the app's map code has changed and the patch no longer applies, try
`git apply --3way`.

## Changing vintage

Shapes and counts are tied to one census. The next block-level counts are from the 2030
census (redistricting data is normally released in 2031).

Build side:

1. Add an entry to `VINTAGES` in `build_census.py` with the API URL, the variable names
   and the TIGER folder and file names. Check all of them against the Census
   documentation; they can change between censuses.
2. Run `uv run build_census.py --all --vintage 2030`. The files are named `*block30` and
   `*bg30`, so the 2020 files stay.

App side, once the files are uploaded and the app loads them:

- Tileset names: `block20` in `frontend/src/map/reference_layers.js`, and `bg_suffix`,
  `bl_suffix` and `block_id` (New Hampshire reads `GEOID20`) in `main/static/main/js/geo.js`.
- The year saved with each submission, in the entry form's `post` in `main/views/main.py`.
  It currently saves 2010 for Illinois and Oklahoma although the map draws 2020 units, so
  check that before relying on the stored year.
- The block group adjacency files (`adj-n-bounds-{state}.json` in S3) used for the
  contiguity warning have to be regenerated for the new block groups.
- Unit IDs change between censuses. Keep the old tilesets and check that nothing matches
  old submissions against new shapes.

Between censuses, the American Community Survey has newer estimates for block groups
but not blocks. The script does not support it.

## Hosting

Do not commit the tiles or put them in `main/static/`: they would go into every Heroku
slug, which is capped at 500 MB. Upload them to object storage such as S3 or Cloudflare
R2, with range requests and CORS enabled.

## Still on Mapbox

Census blocks and block groups:

- [x] Build script for `{state}block20` and `{state}bg20`
- [ ] Build all states and upload them
- [ ] Load them in the app (tested with Delaware, see `app-wiring.patch`)

Other public data (Census TIGER/Line):

- [ ] Congressional districts (`leg2`)
- [ ] State Senate districts (`leg3`)
- [ ] State House districts (`leg4`)
- [ ] Counties (`adm2`)
- [ ] Postcode areas (`pos4`; Census ZCTAs are not identical to USPS ZIP codes)
- [ ] Old block group outlines (`sta5`, labelled 2010; could reuse `bg20`)
- [ ] School districts
- [ ] Tribal boundaries
- [ ] New lookup tables for district names (today keyed by Mapbox Boundaries IDs)

Our uploads (find the original files first):

- [ ] Precincts with election results (`precincts_final`)
- [ ] Chicago wards and community areas
- [ ] NYC council and state assembly districts
- [ ] Commerce City wards and neighborhoods
- [ ] Dane County wards (`danewards`)
- [ ] Drive-specific district layers (the drive's `draw layer` setting)

Mapbox services:

- [ ] Basemap styles (`light-v9`, `streets` and other built-ins, two `districter-team` styles)
- [ ] Fonts and icons for the new basemap
- [ ] Place search (geocoder); PMTiles does not replace it
