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


def quantile(percentile_values, floor=0):
    """A random value following the 10/25/50/75/90th percentiles in the profile."""
    cumulative_probabilities = [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]
    values_at_probabilities = [floor, *percentile_values, percentile_values[-1] * 1.5]
    random_probability = random.random()
    for index in range(1, len(cumulative_probabilities)):
        if random_probability <= cumulative_probabilities[index]:
            share = (random_probability - cumulative_probabilities[index - 1]) / (cumulative_probabilities[index] - cumulative_probabilities[index - 1])
            return values_at_probabilities[index - 1] + share * (values_at_probabilities[index] - values_at_probabilities[index - 1])
    return values_at_probabilities[-1]


def chance(rate):
    return random.random() < rate


def weighted(counts, sample_count):
    return random.choices(list(counts), weights=list(counts.values()), k=sample_count)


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
    longitude = center[0] + random.gauss(0, 0.2)
    latitude = center[1] + random.gauss(0, 0.15)
    radius = math.sqrt(max(area_km2, 0.2) / math.pi)
    corners = random.randint(10, 24)
    ring = []
    for corner_index in range(corners):
        angle = 2 * math.pi * corner_index / corners
        corner_radius = radius * random.uniform(0.7, 1.3)
        ring.append((
            round(longitude + corner_radius * math.cos(angle) / (111 * math.cos(math.radians(latitude))), 6),
            round(latitude + corner_radius * math.sin(angle) / 111, 6),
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

    def seed(self, profile, scale):
        totals = {k: max(1, round(v * scale)) if v else 0 for k, v in profile["totals"].items()}
        centers = {**FALLBACK_CENTERS, **profile["state_centers"]}
        states = {state.abbr.lower(): state for state in State.objects.all()}

        def center(abbr):
            return centers.get(abbr.lower(), (-98.6, 39.8))

        # Accounts. All share one password so any of them can be used to log in.
        hashed_password = make_password(PASSWORD)
        users = [
            User(
                username=f"dummy{i}", email=f"dummy{i}@example.com", password=hashed_password,
                first_name=random.choice(FIRST_NAMES), last_name=random.choice(LAST_NAMES),
                date_joined=past_date(profile["entries_by_year"]),
            )
            for i in range(totals["users"])
        ]
        admin = User(
            username="admin", email="admin@example.com", password=hashed_password,
            is_staff=True, is_superuser=True,
        )
        User.objects.filter(email=admin.email).delete()
        User.objects.bulk_create([admin, *users], batch_size=1000)
        EmailAddress.objects.bulk_create(
            [EmailAddress(user=user, email=user.email, verified=True, primary=True) for user in [admin, *users]],
            batch_size=1000,
        )

        drive_states = weighted(profile["drive_states"], totals["drives"])
        rates = profile["org_rates"]
        organizations = [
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
        owners = [random.choice(organizations) for _ in drive_states]
        for organization, state in zip(owners, drive_states):
            if state not in organization.states:
                organization.states.append(state)
        Organization.objects.bulk_create(organizations)

        rates = profile["drive_rates"]
        drives = []
        for i, (state, organization) in enumerate(zip(drive_states, owners)):
            longitude, latitude = center(state)
            drives.append(Drive(
                name=f"{random.choice(PLACES)} Mapping Drive {i}",
                slug=f"dummy-drive-{i}",
                description=text(random.randint(40, 300), 700),
                state=state,
                organization=organization,
                is_active=chance(rates["is_active"]),
                private=chance(rates["private"]),
                require_user_addresses=chance(rates["require_address"]),
                units=weighted(profile["drive_units"], 1)[0],
                flytox=longitude,
                flytoy=latitude,
            ))
        Drive.objects.bulk_create(drives)

        members = set()
        for organization in organizations:
            members.add((random.choice(users).pk, organization.pk))
        while len(members) < min(totals["memberships"], len(users) * len(organizations)):
            members.add((random.choice(users).pk, random.choice(organizations).pk))
        Membership.objects.bulk_create(
            [Membership(member_id=member_id, organization_id=organization_id) for member_id, organization_id in members]
        )
        AllowList.objects.bulk_create([
            AllowList(email=random.choice(users).email, organization=drive.organization, drive=drive)
            for drive in random.choices(drives, k=totals["allowlist"])
        ])

        # A few drives collect most entries, as in production
        by_state = defaultdict(dict)
        for drive in drives:
            by_state[drive.state.lower()][drive] = quantile(profile["entries_per_drive_q"]) + 0.1

        # Most accounts have no entry; most authors have exactly one
        authors = random.sample(users, k=max(1, int(len(users) * 0.3)))
        rates, lengths = profile["entry_rates"], profile["text_length_q"]

        def answer(field, limit=700):
            return text(quantile(lengths[field], 3), limit) if chance(rates[field]) else ""

        entries, created, units = [], [], []
        for i, state in enumerate(weighted(profile["entry_states"], totals["entries"])):
            drive = None
            if by_state.get(state) and chance(rates["in_drive"]):
                drive = weighted(by_state[state], 1)[0]
            shape = outline(center(state), quantile(profile["area_km2_q"], 0.2))
            unit = drive.units if drive else ("B" if chance(0.1) else "BG")
            units.append((state, unit))
            created.append(past_date(profile["entries_by_year"]))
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
                population=int(quantile(profile["population_q"], 100)),
            ))
        CommunityEntry.objects.bulk_create(entries, batch_size=500)
        # created_at is auto_now_add, so it can only be backdated afterwards
        for entry, when in zip(entries, created):
            entry.created_at = when
        CommunityEntry.objects.bulk_update(entries, ["created_at"], batch_size=500)

        self.link_units(entries, units, profile)
        # Make the admin account an administrator of the busiest organization
        busiest = Counter(entry.organization_id for entry in entries if entry.organization_id).most_common(1)
        Membership.objects.get_or_create(
            member=admin, organization_id=busiest[0][0] if busiest else organizations[0].pk
        )

        Address.objects.bulk_create([
            Address(
                entry=entry, street=f"{random.randint(1, 9999)} {random.choice(PLACES)} Example St",
                city=f"{random.choice(PLACES)}ville", state=entry.state.upper(), zipcode="00000",
            )
            for entry in random.sample(entries, k=min(len(entries), totals["addresses"]))
        ], batch_size=1000)
        Signature.objects.bulk_create([
            Signature(entry=entry, hash=f"{random.getrandbits(256):064x}")
            for entry in random.sample(entries, k=min(len(entries), totals["signatures"]))
        ], batch_size=1000)
        Report.objects.bulk_create([
            Report(community=entry, email=random.choice(users).email, resolved=chance(0.5))
            for entry in random.choices(entries, k=totals["reports"])
        ])

        tags = [Tag.objects.get_or_create(name=name, defaults={"slug": name})[0] for name in TAGS]
        kind = ContentType.objects.get_for_model(CommunityEntry)
        TaggedItem.objects.bulk_create([
            TaggedItem(content_type=kind, object_id=entry.pk, tag=tag)
            for entry in entries
            for tag in random.sample(tags, k=random.randint(0, 4))
        ], batch_size=1000)

        counts = Counter(users=len(users) + 1, organizations=len(organizations), drives=len(drives), entries=len(entries))
        self.stdout.write(self.style.SUCCESS(
            "Created " + ", ".join(f"{count} {name}" for name, count in counts.items())
            + f". Log in as admin@example.com / {PASSWORD}"
        ))

    def link_units(self, entries, units, profile):
        """Attach census units with invented IDs (state code 99 does not exist)."""
        for model, field, unit_is_block, digits, sizes in (
            (CensusBlock, "census_blocks", True, 13, profile["blocks_per_entry_q"]),
            (BlockGroup, "block_groups", False, 10, profile["block_groups_per_entry_q"]),
        ):
            wanted = [
                (entry, max(1, int(quantile(sizes, 1))))
                for entry, (_, unit) in zip(entries, units)
                if (unit == "B") == unit_is_block
            ]
            if not wanted:
                continue
            largest = max(unit_count for _, unit_count in wanted)
            census_units = model.objects.bulk_create(
                [model(census_id=f"99{i:0{digits}d}") for i in range(max(largest, 20000))],
                batch_size=2000,
            )
            through = getattr(CommunityEntry, field).through
            column = f"{model.__name__.lower()}_id"
            through.objects.bulk_create(
                (
                    through(communityentry_id=entry.pk, **{column: unit.pk})
                    for entry, unit_count in wanted
                    for unit in random.sample(census_units, unit_count)
                ),
                batch_size=5000,
            )
