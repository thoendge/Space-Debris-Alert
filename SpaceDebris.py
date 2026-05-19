"""
Orbital Watch – Space Debris Alert
Python Solution – Challenges 1, 2 & 3

CSV columns:
  space_debris_positions.csv : DebrisID, Lat, Long, Alt_km
  satellite_positions.csv    : SatelliteID, X_m, Y_m, Z_m
"""

import csv, math

# ── WGS-84 constants ─────────────────────────
A  = 6_378_137.0
B  = 6_356_752.314245
E2 = 1 - (B / A) ** 2

# ── Challenge 1: DMS → Decimal ───────────────
def dms_to_decimal(s: str) -> float:
    s = s.strip()
    hemi = s[-1].upper()
    s = s[:-1]
    for c in "°'\"":
        s = s.replace(c, " ")
    p = s.split()
    dec = float(p[0]) + float(p[1])/60 + float(p[2])/3600
    if hemi in ("S", "W"):
        dec = -dec
    return round(dec, 6)

def test_samples():
    samples = [
        ("11°37'44\"N",   11.628889),
        ("145°50'21\"W", -145.839167),
        ("12°30'00\"S",  -12.500000),
        ("74°00'00\"W",  -74.000000),
        ("120°45'30\"E", 120.758333),
        ("00°00'01\"N",   0.000278),
    ]
    print("=== Challenge 1 – DMS → Decimal sample check ===")
    for dms, exp in samples:
        r = dms_to_decimal(dms)
        ok = math.isclose(r, exp, abs_tol=1e-6)
        print(f"  {dms:22s} → {r:.6f}  (expected {exp:.6f})  {'✓' if ok else '✗'}")
    print()

# ── Challenge 2: Geodetic → ECEF ─────────────
def geodetic_to_ecef(lat, lon, alt_m):
    lat, lon = math.radians(lat), math.radians(lon)
    N = A / math.sqrt(1 - E2 * math.sin(lat)**2)
    X = (N + alt_m) * math.cos(lat) * math.cos(lon)
    Y = (N + alt_m) * math.cos(lat) * math.sin(lon)
    Z = (N*(1-E2) + alt_m) * math.sin(lat)
    return round(X,2), round(Y,2), round(Z,2)

# ── CSV readers ───────────────────────────────
def read_debris(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            lat = dms_to_decimal(r["Lat"])
            lon = dms_to_decimal(r["Long"])
            alt = float(r["Alt_km"]) * 1000      # km → m
            X, Y, Z = geodetic_to_ecef(lat, lon, alt)
            rows.append({"id": r["DebrisID"],
                         "lat": lat, "lon": lon, "alt": alt,
                         "X": X, "Y": Y, "Z": Z})
    return rows

def read_satellites(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows.append({"name": r["SatelliteID"],
                         "X": float(r["X_m"]),
                         "Y": float(r["Y_m"]),
                         "Z": float(r["Z_m"])})
    return rows

# ── Euclidean distance ────────────────────────
def dist(a, b):
    return math.sqrt((a[0]-b[0])**2+(a[1]-b[1])**2+(a[2]-b[2])**2)

# ── Challenge 1 result ────────────────────────
def challenge1(debris):
    print("=== Challenge 1 – CSV result ===")
    sl = sum(d["lat"] for d in debris)
    sn = sum(d["lon"] for d in debris)
    r  = sl * sn
    print(f"  Sum latitudes  = {sl:.6f}")
    print(f"  Sum longitudes = {sn:.6f}")
    print(f"  Product        = {r:.6f}")
    print(f"  Expected       = 2436297.459044")
    print(f"  Match: {math.isclose(r, 2436297.459044, rel_tol=1e-5)}\n")

# ── Challenge 2 result ────────────────────────
def challenge2(debris):
    print("=== Challenge 2 – ECEF total sum ===")
    total = sum((d["X"]+d["Y"]+d["Z"])/1000 for d in debris)
    print(f"  Total sum (km) = {total:.5f}")
    print(f"  Expected       = -359776.16973")
    print(f"  Match: {math.isclose(total, -359776.16973, rel_tol=1e-4)}\n")

# ── Challenge 3 brute force ───────────────────
def challenge3_brute(debris, satellites):
    print("=== Challenge 3 – Collision Alert (brute force) ===")
    THR = 1000.0
    at_risk, total, pairs = set(), 0.0, []
    for sat in satellites:
        sp = (sat["X"], sat["Y"], sat["Z"])
        for deb in debris:
            d = dist(sp, (deb["X"], deb["Y"], deb["Z"]))
            if d <= THR:
                at_risk.add(sat["name"])
                total += d
                pairs.append((sat["name"], deb["id"], d))
    print(f"  Satellites at risk : {len(at_risk)}")
    for sn, dn, d in pairs:
        print(f"    {sn}  ↔  {dn}  →  {d:.2f} m")
    print(f"  Total distance (m) = {total:.2f}")
    print(f"  Expected           = 1500.00 m  |  3 satellites")
    print(f"  Match: {math.isclose(total, 1500.0, rel_tol=1e-4)}\n")

# ── Entry point ───────────────────────────────
if __name__ == "__main__":
    test_samples()
    debris     = read_debris("space_debris_positions.csv")
    satellites = read_satellites("satellite_positions.csv")
    challenge1(debris)
    challenge2(debris)
    challenge3_brute(debris, satellites)