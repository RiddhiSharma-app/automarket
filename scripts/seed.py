#!/usr/bin/env python
"""Populate the database with realistic marketplace data.

Usage:
    python scripts/seed.py                 # full dataset
    python scripts/seed.py --scale 0.01    # 1% of the full dataset

Existing data in the marketplace tables is truncated first.
"""
import argparse
import csv
import io
import itertools
import os
import random
import re
import sys
import time
from array import array
from datetime import datetime, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import psycopg2  # noqa: E402
from faker import Faker  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402

fake = Faker("en_GB")

# make -> (popularity weight, typical new price, {model: weight})
MAKES = {
    "Ford": (14.0, 21000, {"Fiesta": 30, "Focus": 24, "Kuga": 14, "Puma": 12, "Mondeo": 6, "Ka+": 5, "EcoSport": 5, "S-Max": 4}),
    "Vauxhall": (11.0, 19000, {"Corsa": 38, "Astra": 28, "Mokka": 12, "Insignia": 10, "Grandland": 7, "Crossland": 5}),
    "Volkswagen": (10.0, 25000, {"Golf": 34, "Polo": 26, "Tiguan": 14, "T-Roc": 10, "Passat": 8, "up!": 8}),
    "BMW": (7.0, 36000, {"3 Series": 30, "1 Series": 25, "5 Series": 15, "X1": 12, "X3": 12, "X5": 6}),
    "Mercedes-Benz": (7.0, 38000, {"A-Class": 32, "C-Class": 28, "E-Class": 14, "GLA": 12, "GLC": 14}),
    "Audi": (6.5, 34000, {"A3": 32, "A1": 18, "A4": 20, "Q3": 14, "Q5": 12, "A6": 4}),
    "Nissan": (6.0, 22000, {"Qashqai": 45, "Juke": 30, "Micra": 15, "Leaf": 10}),
    "Toyota": (5.5, 24000, {"Yaris": 30, "Corolla": 25, "Aygo": 20, "C-HR": 15, "RAV4": 10}),
    "Kia": (4.5, 22000, {"Sportage": 35, "Ceed": 25, "Picanto": 20, "Niro": 20}),
    "Hyundai": (4.0, 21000, {"Tucson": 35, "i10": 20, "i20": 18, "i30": 15, "Kona": 12}),
    "Peugeot": (4.0, 20000, {"208": 38, "2008": 25, "308": 20, "3008": 17}),
    "Renault": (3.0, 18000, {"Clio": 55, "Captur": 30, "Megane": 15}),
    "Skoda": (3.0, 22000, {"Octavia": 40, "Fabia": 30, "Superb": 15, "Kodiaq": 15}),
    "MINI": (3.0, 24000, {"Hatch": 60, "Countryman": 28, "Clubman": 12}),
    "Land Rover": (2.5, 48000, {"Range Rover Evoque": 40, "Discovery Sport": 30, "Range Rover Sport": 20, "Defender": 10}),
    "Honda": (2.0, 23000, {"Civic": 45, "Jazz": 30, "CR-V": 25}),
    "Mazda": (1.5, 24000, {"CX-5": 40, "Mazda3": 30, "MX-5": 30}),
    "Volvo": (1.5, 36000, {"XC40": 40, "XC60": 40, "V60": 20}),
    "SEAT": (1.5, 20000, {"Ibiza": 40, "Leon": 40, "Ateca": 20}),
    "Citroen": (1.5, 18000, {"C3": 50, "C4": 25, "C5 Aircross": 25}),
    "Fiat": (1.2, 15000, {"500": 75, "Panda": 25}),
    "Jaguar": (0.8, 42000, {"XE": 30, "XF": 30, "F-Pace": 40}),
    "Tesla": (0.6, 48000, {"Model 3": 65, "Model Y": 35}),
    "Porsche": (0.4, 75000, {"Macan": 45, "Cayenne": 30, "911": 25}),
}

VARIANTS = ["SE", "S", "Zetec", "Titanium", "ST-Line", "Sport", "S line", "M Sport", "AMG Line",
            "GT Line", "Design", "Excel", "Icon", "Life", "Style", "SE L", "Premium", "Black Edition"]

CITIES = [
    ("London", 30), ("Birmingham", 10), ("Manchester", 9), ("Leeds", 6), ("Glasgow", 6),
    ("Liverpool", 5), ("Bristol", 5), ("Sheffield", 4), ("Edinburgh", 4), ("Leicester", 3),
    ("Nottingham", 3), ("Cardiff", 3), ("Newcastle upon Tyne", 3), ("Coventry", 2),
    ("Bradford", 2), ("Belfast", 2), ("Southampton", 2), ("Brighton", 2), ("Plymouth", 1.5),
    ("Reading", 1.5), ("Milton Keynes", 1.5), ("Norwich", 1), ("Aberdeen", 1), ("York", 1),
    ("Exeter", 1), ("Oxford", 1), ("Cambridge", 1), ("Swansea", 1), ("Derby", 1),
    ("Stoke-on-Trent", 1), ("Hull", 1), ("Preston", 1), ("Bournemouth", 1),
    ("Peterborough", 1), ("Inverness", 0.5), ("Carlisle", 0.5),
]

FUELS = [("Petrol", 50), ("Diesel", 30), ("Hybrid", 10), ("Electric", 6), ("Plug-in Hybrid", 4)]
TRANSMISSIONS = [("Manual", 55), ("Automatic", 45)]
BODY_TYPES = [("Hatchback", 40), ("SUV", 30), ("Saloon", 12), ("Estate", 10), ("Coupe", 4),
              ("Convertible", 2), ("MPV", 2)]
COLOURS = [("Black", 18), ("Grey", 18), ("White", 16), ("Silver", 14), ("Blue", 14), ("Red", 10),
           ("Green", 3), ("Orange", 2), ("Yellow", 1), ("Brown", 2), ("Bronze", 2)]
STATUSES = [("active", 85), ("sold", 12), ("withdrawn", 3)]
LEAD_STATUSES = [("new", 50), ("contacted", 30), ("closed", 15), ("won", 5)]
DEALER_SUFFIXES = ["Motors", "Car Sales", "Autos", "Motor Group", "Cars", "Vehicle Centre",
                   "Garage", "Motor Company", "Car Centre"]
EMAIL_DOMAINS = ["gmail.com", "hotmail.co.uk", "yahoo.co.uk", "outlook.com", "btinternet.com",
                 "icloud.com", "sky.com", "live.co.uk"]
EXTRAS = [
    "Full service history.", "One previous owner.", "Two keys.", "Long MOT.",
    "Recent cambelt change.", "Ultra low emissions.", "Ideal first car.", "Cat N repaired.",
    "Part exchange welcome.", "Finance available.", "Warranty included.", "HPI clear.",
]
FEATURES = [
    "Sat nav", "Bluetooth", "Apple CarPlay", "Heated seats", "Parking sensors", "Reversing camera",
    "Cruise control", "Panoramic roof", "Alloy wheels", "Climate control", "Leather interior",
]
LEAD_MESSAGES = [
    "Is this car still available?",
    "Hi, could I book a test drive this weekend?",
    "What's the best price you can do?",
    "Do you offer part exchange? I have a {year} Corsa.",
    "Can you send more photos of the interior please?",
    "Has the cambelt been done?",
    "Is finance available on this one?",
    "Could you confirm the service history?",
    None,
]


def slugify(value):
    value = re.sub(r"[^\w\s-]", "", value.lower())
    return re.sub(r"[-\s]+", "-", value).strip("-")


def split(pairs):
    names, weights = zip(*pairs)
    return list(names), list(itertools.accumulate(weights))


def pick(pairs_cum):
    names, cum = pairs_cum
    return random.choices(names, cum_weights=cum, k=1)[0]


def round_price(p):
    return max(495, int(round(p / 250.0)) * 250 - 5)


def copy_rows(cur, table, columns, rows):
    if not rows:
        return
    buf = io.StringIO()
    csv.writer(buf).writerows(rows)
    buf.seek(0)
    cur.copy_expert(
        "COPY {} ({}) FROM STDIN WITH (FORMAT csv)".format(table, ", ".join(columns)), buf
    )


def log(msg):
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


def truncate(cur):
    cur.execute(
        "TRUNCATE price_alerts, leads, price_history, listing_images, listings, users, dealers "
        "RESTART IDENTITY CASCADE"
    )


def seed_dealers(cur, n, now):
    cities = split(CITIES)
    rows = []
    info = []
    for i in range(1, n + 1):
        city = pick(cities)
        r = random.random()
        if r < 0.55:
            name = f"{fake.last_name()} {random.choice(DEALER_SUFFIXES)}"
        elif r < 0.75:
            name = f"{city} {random.choice(DEALER_SUFFIXES)}"
        else:
            name = fake.company()
        slug = f"{slugify(name)}-{i}"
        postcode = fake.postcode()
        rating = round(min(5.0, max(1.0, random.triangular(2.0, 5.0, 4.5))), 1)
        created = now - timedelta(days=random.randint(30, 365 * 6))
        rows.append((
            i, name, slug, f"sales@{slug}.co.uk", fake.phone_number(),
            fake.street_address().replace("\n", ", "), city, postcode, rating,
            random.random() > 0.03, created,
        ))
        info.append((city, postcode))
    copy_rows(cur, "dealers",
              ["id", "name", "slug", "email", "phone", "address", "city", "postcode", "rating",
               "is_active", "created_at"], rows)
    return info


def seed_listings(conn, cur, n, dealer_info, ph_target, batch_size, now):
    ndealers = len(dealer_info)
    # a small number of large dealer groups hold a big share of stock
    dealer_cum = list(itertools.accumulate(random.paretovariate(1.16) for _ in range(ndealers)))
    dealer_ids = range(1, ndealers + 1)

    make_names = list(MAKES.keys())
    make_cum = list(itertools.accumulate(MAKES[m][0] for m in make_names))
    model_tables = {m: split(list(MAKES[m][2].items())) for m in make_names}
    cities = split(CITIES)
    fuels, transmissions = split(FUELS), split(TRANSMISSIONS)
    bodies, colours, statuses = split(BODY_TYPES), split(COLOURS), split(STATUSES)

    current_year = now.year
    ph_mean = max(ph_target / float(n) - 0.5, 0.1)

    listing_dealer = array("i")
    listing_price = array("i")
    listing_created = array("d")
    ph_count = 0
    img_count = 0

    listing_cols = ["id", "dealer_id", "title", "make", "model", "variant", "year", "price",
                    "mileage", "fuel_type", "transmission", "body_type", "colour", "city",
                    "postcode", "description", "status", "views", "created_at", "updated_at"]

    for start in range(0, n, batch_size):
        size = min(batch_size, n - start)
        b_dealers = random.choices(dealer_ids, cum_weights=dealer_cum, k=size)
        b_makes = random.choices(make_names, cum_weights=make_cum, k=size)
        rows, images, history = [], [], []

        for j in range(size):
            lid = start + j + 1
            dealer_id = b_dealers[j]
            make = b_makes[j]
            models, model_cum = model_tables[make]
            model = random.choices(models, cum_weights=model_cum, k=1)[0]
            variant = random.choice(VARIANTS) if random.random() < 0.85 else None

            age = min(int(random.expovariate(1 / 4.5)), 20)
            year = current_year - age
            age_years = max(age, 0.4)
            mileage = max(50, int(age_years * random.gauss(8500, 2500))) + random.randint(0, 2500)

            base_price = MAKES[make][1]
            price = base_price * (0.85 ** age_years) * random.uniform(0.85, 1.15)
            price *= max(0.55, 1 - mileage / 400000.0)
            price = round_price(price)

            fuel = "Electric" if make == "Tesla" else pick(fuels)
            transmission = "Automatic" if fuel == "Electric" else pick(transmissions)

            d_city, d_postcode = dealer_info[dealer_id - 1]
            city = d_city if random.random() < 0.92 else pick(cities)

            created = now - timedelta(
                days=min(random.expovariate(1 / 90.0), 720), seconds=random.randint(0, 86400)
            )
            status = pick(statuses)
            colour = pick(colours)
            title = " ".join(str(p) for p in (year, make, model, variant) if p)
            description = (
                f"{year} {make} {model}{' ' + variant if variant else ''} in {colour.lower()}. "
                f"{fuel}, {transmission.lower()}, {mileage:,} miles. "
                f"{random.choice(EXTRAS)} {', '.join(random.sample(FEATURES, 3))}."
            )
            views = int(random.expovariate(1 / 140.0))

            # price history: first entry at listing time, last entry is the current price
            k = min(1 + int(random.expovariate(1 / ph_mean)), 30)
            start_price = price * random.uniform(1.03, 1.18) if k > 1 else price
            span = (now - created).total_seconds()
            offsets = sorted(random.random() for _ in range(k - 1))
            history.append((lid, round_price(start_price) if k > 1 else price, created))
            for idx, off in enumerate(offsets, start=1):
                if idx == k - 1:
                    p = price
                else:
                    p = round_price(start_price + (price - start_price) * idx / (k - 1))
                history.append((lid, p, created + timedelta(seconds=off * span)))
            ph_count += k

            updated = history[-1][2]
            rows.append((lid, dealer_id, title, make, model, variant, year, price, mileage, fuel,
                         transmission, pick(bodies), colour, city, d_postcode, description,
                         status, views, created, updated))

            for pos in range(random.choice((1, 1, 2, 2, 3))):
                images.append((lid, f"https://cdn.automarket.co.uk/listings/{lid}/{pos}.jpg",
                               pos, created))

            listing_dealer.append(dealer_id)
            listing_price.append(price)
            listing_created.append(created.timestamp())

        copy_rows(cur, "listings", listing_cols, rows)
        copy_rows(cur, "listing_images", ["listing_id", "url", "position", "created_at"], images)
        copy_rows(cur, "price_history", ["listing_id", "price", "changed_at"], history)
        img_count += len(images)
        conn.commit()
        log(f"  listings {start + size:,}/{n:,}  (price_history so far {ph_count:,})")

    return listing_dealer, listing_price, listing_created, ph_count, img_count


def seed_users(conn, cur, ndealers, nbuyers, batch_size, now):
    pw = get_password_hash("password123")
    cols = ["id", "email", "hashed_password", "full_name", "role", "dealer_id", "is_active",
            "created_at"]
    rows = [(1, "admin@automarket.co.uk", pw, "AutoMarket Admin", "admin", None, True, now)]
    uid = 2
    for d in range(1, ndealers + 1):
        rows.append((uid, f"manager{d}@dealers.automarket.co.uk", pw, fake.name(), "dealer", d,
                     True, now - timedelta(days=random.randint(1, 1500))))
        uid += 1
        if len(rows) >= batch_size:
            copy_rows(cur, "users", cols, rows)
            rows = []
    first_buyer = uid
    for _ in range(nbuyers):
        first, last = fake.first_name(), fake.last_name()
        email = f"{first}.{last}.{uid}@{random.choice(EMAIL_DOMAINS)}".lower().replace("'", "")
        rows.append((uid, email, pw, f"{first} {last}", "buyer", None, random.random() > 0.02,
                     now - timedelta(days=random.randint(0, 900))))
        uid += 1
        if len(rows) >= batch_size:
            copy_rows(cur, "users", cols, rows)
            rows = []
    copy_rows(cur, "users", cols, rows)
    conn.commit()
    return first_buyer, uid - 1


def seed_leads(conn, cur, n, listing_dealer, listing_created, buyer_range, batch_size, now):
    nlistings = len(listing_dealer)
    hot = random.sample(range(1, nlistings + 1), k=max(1, nlistings // 20))
    statuses = split(LEAD_STATUSES)
    now_ts = now.timestamp()
    cols = ["listing_id", "dealer_id", "user_id", "name", "email", "phone", "message", "status",
            "crm_ref", "created_at"]
    rows = []
    for i in range(n):
        lid = random.choice(hot) if random.random() < 0.6 else random.randint(1, nlistings)
        created_ts = listing_created[lid - 1]
        created = datetime.fromtimestamp(created_ts + random.random() * (now_ts - created_ts))
        first, last = fake.first_name(), fake.last_name()
        user_id = random.randint(*buyer_range) if random.random() < 0.35 else None
        msg = random.choice(LEAD_MESSAGES)
        if msg:
            msg = msg.format(year=random.randint(2008, 2018))
        crm_ref = f"CRM-{random.getrandbits(40):010X}" if random.random() < 0.7 else None
        rows.append((
            lid, listing_dealer[lid - 1], user_id, f"{first} {last}",
            f"{first}.{last}{random.randint(1, 999)}@{random.choice(EMAIL_DOMAINS)}".lower().replace("'", ""),
            f"07{random.randint(100000000, 999999999)}", msg, pick(statuses), crm_ref, created,
        ))
        if len(rows) >= batch_size:
            copy_rows(cur, "leads", cols, rows)
            conn.commit()
            rows = []
            log(f"  leads {i + 1:,}/{n:,}")
    copy_rows(cur, "leads", cols, rows)
    conn.commit()


def seed_alerts(conn, cur, n, listing_price, buyer_range, now):
    rows = []
    nlistings = len(listing_price)
    for _ in range(n):
        lid = random.randint(1, nlistings)
        price = listing_price[lid - 1]
        target = round_price(price * random.uniform(0.8, 0.95)) if random.random() < 0.5 else None
        rows.append((random.randint(*buyer_range), lid, target, price, random.random() < 0.9,
                     None, now - timedelta(days=random.randint(0, 120))))
    copy_rows(cur, "price_alerts",
              ["user_id", "listing_id", "target_price", "last_seen_price", "is_active",
               "last_notified_at", "created_at"], rows)
    conn.commit()


def main():
    parser = argparse.ArgumentParser(description="Seed AutoMarket with realistic data")
    parser.add_argument("--scale", type=float, default=1.0)
    parser.add_argument("--dealers", type=int, default=20000)
    parser.add_argument("--listings", type=int, default=1000000)
    parser.add_argument("--price-history", type=int, default=5000000)
    parser.add_argument("--leads", type=int, default=300000)
    parser.add_argument("--buyers", type=int, default=50000)
    parser.add_argument("--alerts", type=int, default=25000)
    parser.add_argument("--batch-size", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    Faker.seed(args.seed)

    s = args.scale
    n_dealers = max(5, int(args.dealers * s))
    n_listings = max(50, int(args.listings * s))
    n_history = max(n_listings, int(args.price_history * s))
    n_leads = max(10, int(args.leads * s))
    n_buyers = max(10, int(args.buyers * s))
    n_alerts = max(5, int(args.alerts * s))

    now = datetime.utcnow().replace(microsecond=0)
    started = time.time()
    conn = psycopg2.connect(settings.DATABASE_URL)
    cur = conn.cursor()

    log("Truncating tables")
    truncate(cur)
    conn.commit()

    log(f"Seeding {n_dealers:,} dealers")
    dealer_info = seed_dealers(cur, n_dealers, now)
    conn.commit()

    log(f"Seeding {n_listings:,} listings (~{n_history:,} price history rows)")
    listing_dealer, listing_price, listing_created, ph_count, img_count = seed_listings(
        conn, cur, n_listings, dealer_info, n_history, args.batch_size, now
    )

    log(f"Seeding users ({n_dealers:,} dealer staff, {n_buyers:,} buyers)")
    buyer_range = seed_users(conn, cur, n_dealers, n_buyers, args.batch_size, now)

    log(f"Seeding {n_leads:,} leads")
    seed_leads(conn, cur, n_leads, listing_dealer, listing_created, buyer_range,
               args.batch_size, now)

    log(f"Seeding {n_alerts:,} price alerts")
    seed_alerts(conn, cur, n_alerts, listing_price, buyer_range, now)

    log("Resetting sequences")
    for table in ("dealers", "listings", "users"):
        cur.execute(
            f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
            f"(SELECT COALESCE(MAX(id), 1) FROM {table}))"
        )
    conn.commit()

    log("Analyzing")
    conn.autocommit = True
    cur.execute("ANALYZE")

    cur.close()
    conn.close()
    log(
        f"Done in {time.time() - started:.0f}s: {n_dealers:,} dealers, {n_listings:,} listings, "
        f"{img_count:,} images, {ph_count:,} price history rows, {n_leads:,} leads, "
        f"{n_alerts:,} alerts. All seeded users have password 'password123'."
    )


if __name__ == "__main__":
    main()
