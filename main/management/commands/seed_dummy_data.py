"""
Fill a local database with made-up data shaped like production.

dummy_profile.json holds aggregate statistics only (counts, rates, size ranges and
rounded state centers). Every name, email, address, text and polygon is invented here.

    python manage.py seed_dummy_data            # production-sized
    python manage.py seed_dummy_data --scale 0.1
"""
import json
import math
import os
import random
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone as dt_timezone
from pathlib import Path

from allauth.account.models import EmailAddress
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.contrib.contenttypes.models import ContentType
from django.contrib.gis.geos import Polygon
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from taggit.models import Tag, TaggedItem

from main.models import (
    Address, AllowList, BlockGroup, CensusBlock, CommunityEntry, Drive,
    Membership, Organization, Report, Signature, State, User,
)

PROFILE = Path(__file__).with_name("dummy_profile.json")
LOCAL_HOSTS = {"db", "localhost", "127.0.0.1"}
PASSWORD = "password"

# Rough (longitude, latitude) for states with too few entries to appear in the profile
FALLBACK_CENTERS = {
    "al": (-86.8, 32.8), "ak": (-149.9, 61.2), "ct": (-72.7, 41.6), "dc": (-77.0, 38.9),
    "hi": (-157.8, 21.3), "id": (-116.2, 43.6), "ia": (-93.6, 41.6), "in": (-86.2, 39.8),
    "ks": (-96.7, 38.5), "ky": (-85.3, 37.8), "la": (-91.8, 30.9), "md": (-76.8, 39.0),
    "mn": (-93.3, 45.0), "mo": (-92.3, 38.5), "ms": (-90.2, 32.3), "mt": (-110.0, 46.9),
    "nd": (-100.5, 47.4), "ne": (-97.0, 41.2), "nh": (-71.5, 43.2), "nm": (-106.6, 35.1),
    "or": (-122.7, 45.0), "ri": (-71.4, 41.7), "sd": (-99.4, 44.3), "vt": (-72.6, 44.1),
    "wv": (-80.6, 38.6), "wy": (-106.3, 42.9),
}
WORDS = (
    "neighborhood school park library market transit river farm church clinic family "
    "local shared housing jobs bus road water festival center youth senior garden "
    "business community we our and the with near for many together need care about"
).split()
PLACES = (
    "Maple Cedar Riverside Hillcrest Lakeview Fairmont Brookside Oakridge Sunset "
    "Meadow Harbor Summit Willow Prairie Franklin Liberty Highland Orchard"
).split()
FIRST_NAMES = "Alex Sam Jordan Taylor Casey Riley Morgan Avery Quinn Rowan Jamie Drew".split()
LAST_NAMES = "Rivera Chen Okafor Patel Nguyen Garcia Kim Johnson Haddad Silva Brown Cohen".split()
TAGS = "schools housing transit parks farming health jobs culture environment safety".split()


def quantile(points, floor=0):
    """A random value following the 10/25/50/75/90th percentiles in the profile."""
    xs = [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]
    ys = [floor, *points, points[-1] * 1.5]
    u = random.random()
    for i in range(1, len(xs)):
        if u <= xs[i]:
            share = (u - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + share * (ys[i] - ys[i - 1])
    return ys[-1]


def chance(rate):
    return random.random() < rate


def weighted(counts, k):
    return random.choices(list(counts), weights=list(counts.values()), k=k)


def text(length, limit):
    words = []
    size = 0
    while size < min(length, limit):
        word = random.choice(WORDS)
        words.append(word)
        size += len(word) + 1
    return " ".join(words).capitalize()[: min(int(length), limit)].strip() or "Local"


def outline(center, area_km2):
    """An irregular, non self-intersecting ring of roughly the given area."""
    lon = center[0] + random.gauss(0, 0.2)
    lat = center[1] + random.gauss(0, 0.15)
    radius = math.sqrt(max(area_km2, 0.2) / math.pi)
    corners = random.randint(10, 24)
    ring = []
    for i in range(corners):
        angle = 2 * math.pi * i / corners
        r = radius * random.uniform(0.7, 1.3)
        ring.append((
            round(lon + r * math.cos(angle) / (111 * math.cos(math.radians(lat))), 6),
            round(lat + r * math.sin(angle) / 111, 6),
        ))
    ring.append(ring[0])
    return Polygon(ring, srid=4326)


def past_date(by_year):
    year = int(weighted(by_year, 1)[0])
    start = datetime(year, 1, 1, tzinfo=dt_timezone.utc)
    end = min(datetime(year + 1, 1, 1, tzinfo=dt_timezone.utc), timezone.now())
    return start + timedelta(seconds=random.uniform(0, (end - start).total_seconds()))


class Command(BaseCommand):
    help = "Fill a LOCAL database with made-up data shaped like production."

    def add_arguments(self, parser):
        parser.add_argument("--scale", type=float, default=1.0, help="Fraction of production size")
        parser.add_argument("--seed", type=int, default=1)

    def handle(self, *args, scale, seed, **options):
        host = settings.DATABASES["default"].get("HOST")
        if os.environ.get("DATABASE_URL") or host not in LOCAL_HOSTS:
            raise CommandError("Refusing to run: this is not the local database. Use ENV_FILE=local.env.")
        if Organization.objects.exists() or CommunityEntry.objects.exists():
            raise CommandError("The database already has organizations or entries; seed an empty one.")

        random.seed(seed)
        profile = json.loads(PROFILE.read_text())
        if not State.objects.exists():
            call_command("loaddata", "states.json", verbosity=0)
        with transaction.atomic():
            self.seed(profile, scale)

    def seed(self, p, scale):
        totals = {k: max(1, round(v * scale)) if v else 0 for k, v in p["totals"].items()}
        centers = {**FALLBACK_CENTERS, **p["state_centers"]}
        states = {s.abbr.lower(): s for s in State.objects.all()}

        def center(abbr):
            return centers.get(abbr.lower(), (-98.6, 39.8))

        # Accounts. All share one password so any of them can be used to log in.
        hashed = make_password(PASSWORD)
        users = [
            User(
                username=f"dummy{i}", email=f"dummy{i}@example.com", password=hashed,
                first_name=random.choice(FIRST_NAMES), last_name=random.choice(LAST_NAMES),
                date_joined=past_date(p["entries_by_year"]),
            )
            for i in range(totals["users"])
        ]
        admin = User(
            username="admin", email="admin@example.com", password=hashed,
            is_staff=True, is_superuser=True,
        )
        User.objects.filter(email=admin.email).delete()
        User.objects.bulk_create([admin, *users], batch_size=1000)
        EmailAddress.objects.bulk_create(
            [EmailAddress(user=u, email=u.email, verified=True, primary=True) for u in [admin, *users]],
            batch_size=1000,
        )

        drive_states = weighted(p["drive_states"], totals["drives"])
        rates = p["org_rates"]
        orgs = [
            Organization(
                name=f"{random.choice(PLACES)} Civic Group {i}",
                slug=f"dummy-org-{i}",
                description=text(random.randint(40, 300), 500) if chance(rates["has_description"]) else "",
                ext_link=f"https://example.org/{i}" if chance(rates["has_link"]) else "",
                states=[random.choice(drive_states)],
                verified=chance(rates["verified"]),
                government=chance(rates["government"]),
            )
            for i in range(totals["organizations"])
        ]
        owners = [random.choice(orgs) for _ in drive_states]
        for org, state in zip(owners, drive_states):
            if state not in org.states:
                org.states.append(state)
        Organization.objects.bulk_create(orgs)

        rates = p["drive_rates"]
        drives = []
        for i, (state, org) in enumerate(zip(drive_states, owners)):
            lon, lat = center(state)
            drives.append(Drive(
                name=f"{random.choice(PLACES)} Mapping Drive {i}",
                slug=f"dummy-drive-{i}",
                description=text(random.randint(40, 300), 700),
                state=state,
                organization=org,
                is_active=chance(rates["is_active"]),
                private=chance(rates["private"]),
                require_user_addresses=chance(rates["require_address"]),
                units=weighted(p["drive_units"], 1)[0],
                flytox=lon,
                flytoy=lat,
            ))
        Drive.objects.bulk_create(drives)

        members = set()
        for org in orgs:
            members.add((random.choice(users).pk, org.pk))
        while len(members) < min(totals["memberships"], len(users) * len(orgs)):
            members.add((random.choice(users).pk, random.choice(orgs).pk))
        Membership.objects.bulk_create(
            [Membership(member_id=m, organization_id=o) for m, o in members]
        )
        AllowList.objects.bulk_create([
            AllowList(email=random.choice(users).email, organization=d.organization, drive=d)
            for d in random.choices(drives, k=totals["allowlist"])
        ])

        # A few drives collect most entries, as in production
        by_state = defaultdict(dict)
        for drive in drives:
            by_state[drive.state.lower()][drive] = quantile(p["entries_per_drive_q"]) + 0.1

        # Most accounts have no entry; most authors have exactly one
        authors = random.sample(users, k=max(1, int(len(users) * 0.3)))
        rates, lengths = p["entry_rates"], p["text_length_q"]

        def answer(field, limit=700):
            return text(quantile(lengths[field], 3), limit) if chance(rates[field]) else ""

        entries, created, units = [], [], []
        for i, state in enumerate(weighted(p["entry_states"], totals["entries"])):
            drive = None
            if by_state.get(state) and chance(rates["in_drive"]):
                drive = weighted(by_state[state], 1)[0]
            shape = outline(center(state), quantile(p["area_km2_q"], 0.2))
            unit = drive.units if drive else ("B" if chance(0.1) else "BG")
            units.append((state, unit))
            created.append(past_date(p["entries_by_year"]))
            author = authors[i] if i < len(authors) else random.choice(authors)
            entries.append(CommunityEntry(
                entry_ID=str(uuid.UUID(int=random.getrandbits(128), version=4)),
                user=author,
                user_name=f"{author.first_name} {author.last_name}",
                drive=drive,
                organization=drive.organization if drive else None,
                state=state,
                state_obj=states.get(state),
                entry_name=text(quantile(lengths["entry_name"], 3), 100),
                entry_reason=answer("entry_reason", 500),
                cultural_interests=answer("cultural_interests"),
                economic_interests=answer("economic_interests"),
                comm_activities=answer("comm_activities"),
                other_considerations=answer("other_considerations"),
                census_blocks_polygon=shape,
                census_blocks_polygon_array=[shape],
                private=chance(rates["private"]),
                admin_approved=chance(rates["approved"]),
                population=int(quantile(p["population_q"], 100)),
            ))
        CommunityEntry.objects.bulk_create(entries, batch_size=500)
        # created_at is auto_now_add, so it can only be backdated afterwards
        for entry, when in zip(entries, created):
            entry.created_at = when
        CommunityEntry.objects.bulk_update(entries, ["created_at"], batch_size=500)

        self.link_units(entries, units, p)
        # Make the admin account an administrator of the busiest organization
        busiest = Counter(e.organization_id for e in entries if e.organization_id).most_common(1)
        Membership.objects.get_or_create(
            member=admin, organization_id=busiest[0][0] if busiest else orgs[0].pk
        )

        Address.objects.bulk_create([
            Address(
                entry=e, street=f"{random.randint(1, 9999)} {random.choice(PLACES)} Example St",
                city=f"{random.choice(PLACES)}ville", state=e.state.upper(), zipcode="00000",
            )
            for e in random.sample(entries, k=min(len(entries), totals["addresses"]))
        ], batch_size=1000)
        Signature.objects.bulk_create([
            Signature(entry=e, hash=f"{random.getrandbits(256):064x}")
            for e in random.sample(entries, k=min(len(entries), totals["signatures"]))
        ], batch_size=1000)
        Report.objects.bulk_create([
            Report(community=e, email=random.choice(users).email, resolved=chance(0.5))
            for e in random.choices(entries, k=totals["reports"])
        ])

        tags = [Tag.objects.get_or_create(name=name, defaults={"slug": name})[0] for name in TAGS]
        kind = ContentType.objects.get_for_model(CommunityEntry)
        TaggedItem.objects.bulk_create([
            TaggedItem(content_type=kind, object_id=e.pk, tag=tag)
            for e in entries
            for tag in random.sample(tags, k=random.randint(0, 4))
        ], batch_size=1000)

        counts = Counter(users=len(users) + 1, organizations=len(orgs), drives=len(drives), entries=len(entries))
        self.stdout.write(self.style.SUCCESS(
            "Created " + ", ".join(f"{n} {name}" for name, n in counts.items())
            + f". Log in as admin@example.com / {PASSWORD}"
        ))

    def link_units(self, entries, units, p):
        """Attach census units with invented IDs (state code 99 does not exist)."""
        for model, field, unit_is_block, digits, sizes in (
            (CensusBlock, "census_blocks", True, 13, p["blocks_per_entry_q"]),
            (BlockGroup, "block_groups", False, 10, p["block_groups_per_entry_q"]),
        ):
            wanted = [
                (entry, max(1, int(quantile(sizes, 1))))
                for entry, (_, unit) in zip(entries, units)
                if (unit == "B") == unit_is_block
            ]
            if not wanted:
                continue
            largest = max(n for _, n in wanted)
            pool = model.objects.bulk_create(
                [model(census_id=f"99{i:0{digits}d}") for i in range(max(largest, 20000))],
                batch_size=2000,
            )
            through = getattr(CommunityEntry, field).through
            column = f"{model.__name__.lower()}_id"
            through.objects.bulk_create(
                (
                    through(communityentry_id=entry.pk, **{column: unit.pk})
                    for entry, n in wanted
                    for unit in random.sample(pool, n)
                ),
                batch_size=5000,
            )
