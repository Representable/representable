"""Builds census block and block group tilesets as PMTiles.

Shapes come from TIGER/Line, population counts from the Census API (the PL 94-171
redistricting data). Each tileset is named like the Mapbox one it replaces, and so
is the layer inside it, such as {state}block20 and {state}bg20. To move to another
census, add it to VINTAGES and see "Changing vintage" in the README.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import shapefile

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "out"

STATE_FIPS = dict(
    pair.split(":")
    for pair in (
        "al:01 ak:02 az:04 ar:05 ca:06 co:08 ct:09 de:10 dc:11 fl:12 ga:13 hi:15 id:16 "
        "il:17 in:18 ia:19 ks:20 ky:21 la:22 me:23 md:24 ma:25 mi:26 mn:27 ms:28 mo:29 "
        "mt:30 ne:31 nv:32 nh:33 nj:34 nm:35 ny:36 nc:37 nd:38 oh:39 ok:40 or:41 pa:42 "
        "ri:44 sc:45 sd:46 tn:47 tx:48 ut:49 vt:50 va:51 wa:53 wv:54 wi:55 wy:56 pr:72"
    ).split()
)

# Everything that differs between censuses. The keys of "population" are the property
# names in the tiles (what the map code reads), the values are Census API variables.
VINTAGES = {
    2020: {
        "api_url": "https://api.census.gov/data/2020/dec/pl",
        "population": {
            "tot": "P1_001N",
            "whi_alo": "P1_003N",
            "bla_alo": "P1_004N",
            "nat_alo": "P1_005N",
            "asi_alo": "P1_006N",
            "pci_alo": "P1_007N",
            "sor_alo": "P1_008N",
            "Htot": "P2_002N",
        },
        "units": {
            "block": {"suffix": "block20", "tiger": "TABBLOCK20", "file": "tabblock20"},
            "bg": {"suffix": "bg20", "tiger": "BG", "file": "bg"},
        },
    },
}
DEFAULT_VINTAGE = 2020

# our name for a unit -> the Census API's
API_GEOGRAPHY = {"block": "block", "bg": "block group"}


def load_api_key():
    key = os.environ.get("CENSUS_API_KEY")
    env_file = ROOT / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text().splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "CENSUS_API_KEY":
                key = value.strip().strip("\"'")
    if not key:
        sys.exit("Set CENSUS_API_KEY in tiles/.env (see .env.example)")
    return key


def download(url, destination, query=None):
    """Saves url to destination once; later runs reuse the file.

    The query is passed apart from the url so that the API key stays out of errors.
    """
    if destination.exists():
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    full_url = f"{url}?{urllib.parse.urlencode(query)}" if query else url
    request = urllib.request.Request(full_url, headers={"User-Agent": "representable-tiles"})
    print(f"  downloading {destination.name}", flush=True)
    try:
        with urllib.request.urlopen(request, timeout=600) as response, partial.open("wb") as file:
            shutil.copyfileobj(response, file)
    except urllib.error.URLError as error:
        partial.unlink(missing_ok=True)
        sys.exit(f"Could not download {url}: {error}")
    partial.replace(destination)
    return destination


def fetch_population(vintage, state, unit, api_key):
    """Returns {GEOID: {property: count}} for every unit in the state."""
    census = VINTAGES[vintage]
    variables = census["population"]
    path = DATA / f"{state}_{census['units'][unit]['suffix']}_population.json"
    query = [
        ("get", ",".join(variables.values())),
        ("for", f"{API_GEOGRAPHY[unit]}:*"),
        ("in", f"state:{STATE_FIPS[state]}"),
        ("in", "county:*"),
        ("in", "tract:*"),
        ("key", api_key),
    ]
    download(census["api_url"], path, query)
    try:
        header, *rows = json.loads(path.read_text())
    except ValueError:
        # the API answers a bad key with an HTML page and status 200
        path.unlink()
        sys.exit("The Census API did not return data. Check CENSUS_API_KEY.")
    geography = ["state", "county", "tract", API_GEOGRAPHY[unit]]
    population = {}
    for row in rows:
        record = dict(zip(header, row))
        geoid = "".join(record[part] for part in geography)
        population[geoid] = {name: int(record[variable]) for name, variable in variables.items()}
    return population


def write_features(vintage, shapefile_zip, population, destination):
    """Joins shapes to counts as newline-delimited GeoJSON and returns the number written."""
    with tempfile.TemporaryDirectory(dir=DATA) as folder:
        with zipfile.ZipFile(shapefile_zip) as archive:
            archive.extractall(folder)
        shp = next(Path(folder).glob("*.shp"))
        count = 0
        with shapefile.Reader(str(shp)) as reader, destination.open("w") as output:
            for item in reader.iterShapeRecords():
                record = item.record.as_dict()
                # block files name their columns after the vintage, block group files may not
                geoid_field = f"GEOID{vintage % 100:02d}"
                geoid = record.get(geoid_field) or record["GEOID"]
                if geoid not in population:
                    sys.exit(f"No population for {geoid} in {shapefile_zip.name}")
                # geo.js identifies units by GEOCODE, except GEOID20 for New Hampshire blocks
                properties = {"GEOID": geoid, geoid_field: geoid, "GEOCODE": geoid, **population[geoid]}
                feature = {"type": "Feature", "properties": properties, "geometry": item.shape.__geo_interface__}
                output.write(json.dumps(feature, separators=(",", ":")) + "\n")
                count += 1
    if count != len(population):
        sys.exit(f"{shapefile_zip.name} has {count} shapes but the API returned {len(population)} units")
    return count


def build(vintage, state, unit, api_key):
    settings = VINTAGES[vintage]["units"][unit]
    name = state + settings["suffix"]
    print(name, flush=True)

    fips = STATE_FIPS[state]
    zip_name = f"tl_{vintage}_{fips}_{settings['file']}.zip"
    shapes = download(
        f"https://www2.census.gov/geo/tiger/TIGER{vintage}/{settings['tiger']}/{zip_name}", DATA / zip_name
    )
    population = fetch_population(vintage, state, unit, api_key)

    features = DATA / f"{name}.geojsonl"
    count = write_features(vintage, shapes, population, features)

    OUT.mkdir(exist_ok=True)
    partial = OUT / f"{name}.partial.pmtiles"
    subprocess.run(
        [
            "tippecanoe",
            "--force",
            "--quiet",
            "--read-parallel",
            f"--temporary-directory={DATA}",  # /tmp is often a small RAM disk
            f"--output={partial}",
            f"--name={name}",
            f"--layer={name}",
            "--minimum-zoom=0",
            "--maximum-zoom=13",
            "--attribution=U.S. Census Bureau",
            # keep neighbouring units from pulling apart when simplified
            "--no-simplification-of-shared-nodes",
            "--drop-densest-as-needed",
            # otherwise small blocks vanish when zoomed out and cannot be selected
            "--no-tiny-polygon-reduction",
            str(features),
        ],
        check=True,
    )
    partial.replace(OUT / f"{name}.pmtiles")
    features.unlink()
    total = sum(counts["tot"] for counts in population.values())
    size = (OUT / f"{name}.pmtiles").stat().st_size / 1e6
    print(f"  {count:,} features, population {total:,}, {size:.1f} MB")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("states", nargs="*", type=str.lower, help="state abbreviations, such as de ny")
    parser.add_argument("--all", action="store_true", help="every state, DC and Puerto Rico")
    parser.add_argument("--unit", choices=API_GEOGRAPHY, action="append", help="default: both")
    parser.add_argument("--vintage", type=int, choices=VINTAGES, default=DEFAULT_VINTAGE, help="census year")
    arguments = parser.parse_args()

    states = list(STATE_FIPS) if arguments.all else arguments.states
    if not states:
        parser.error("name at least one state, or pass --all")
    unknown = [state for state in states if state not in STATE_FIPS]
    if unknown:
        parser.error(f"unknown state: {', '.join(unknown)}")
    if not shutil.which("tippecanoe"):
        sys.exit("tippecanoe 2.17 or newer is required: https://github.com/felt/tippecanoe")

    api_key = load_api_key()
    for state in states:
        for unit in arguments.unit or API_GEOGRAPHY:
            build(arguments.vintage, state, unit, api_key)


if __name__ == "__main__":
    main()
