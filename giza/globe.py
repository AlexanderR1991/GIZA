"""One horizontal tie for orientation. No registration of local stone geometry."""
import math
from .model import ROOT, digest, encode, load, require

BOOK = ROOT / "data/coast.json"
DASH_CENTRE_NE = (100000.023, 499999.987)
E1_NE = (99998.554, 499997.917)
E1_DMS = ((29, 58, 45.00041), (31, 8, 3.05680))
A = 6378137.0
INV_F = 298.257223563
E2 = (2 - 1 / INV_F) / INV_F
SCALE = 2_000_000


def decimal(dms):
    d, m, s = dms
    return d + m / 60 + s / 3600


def horizontal(north, east):
    """First-order local offset in metres, intended for the short E1–centre tie."""
    lat, lon = map(decimal, E1_DMS)
    phi = math.radians(lat)
    den = 1 - E2 * math.sin(phi)**2
    nu = A / math.sqrt(den)
    rho = nu * (1 - E2) / den
    return (lat + math.degrees((north - E1_NE[0]) / rho),
            lon + math.degrees((east - E1_NE[1]) / (nu * math.cos(phi))))


def xyz(lon, lat, lift=0):
    """Cartesian axes Greenwich, 90° east, north pole. Lift is a drawing offset."""
    lam, phi = map(math.radians, (lon, lat))
    r = A / SCALE / math.sqrt(1 - E2 * math.sin(phi)**2)
    u = (r + lift) * math.cos(phi)
    return (u * math.cos(lam), u * math.sin(lam), (r * (1 - E2) + lift) * math.sin(phi))


def map_data():
    data = load(BOOK)
    require(data["schema"] == "giza.coast/v1" and data["order"] == "longitude,latitude"
            and data["decimal_degrees"] is True, "Check coordinate order")
    for path in [*data["coast"], data["nile"]]:
        require(len(path) >= 2 and all(abs(x) <= 180 and abs(y) <= 90 for x, y in path),
                "Check map line")
    return data


def report():
    lat, lon = horizontal(*DASH_CENTRE_NE)
    e1_lat, e1_lon = map(decimal, E1_DMS)
    data = map_data()
    inputs = {
        "E1": {"station": "GI.5", "date": "2018-02-26", "gpmp_ne_m": list(E1_NE),
               "latitude": e1_lat, "longitude": e1_lon, "height_alexandria_m": 197.555,
               "source": "https://aeraweb.org/wp-content/uploads/2022/08/aeragram19_1.pdf#page=19"},
        "D15": {"gpmp_ne_m": list(DASH_CENTRE_NE), "local_axis_uncertainty_m": .049,
                "source": "https://aeraweb.org/wp-content/uploads/2022/08/aeragram16_2.pdf#page=11"},
        "ellipsoid": {"name": "WGS84", "a_m": A, "inverse_flattening": INV_F},
        "coast_sha256": digest(BOOK.read_bytes()),
    }
    return {
        "schema": "giza.globe/v1", **inputs, "source_sha256": digest(encode(inputs)),
        "card": {"latitude": round(lat, 10), "longitude": round(lon, 10),
                 "offset_ne_m": [round(x-y, 3) for x, y in zip(DASH_CENTRE_NE, E1_NE)],
                 "ellipsoid_height_m": None, "absolute_accuracy_m": None},
        "authority": "orientation_only", "registered_3d": False, "scale_denominator": SCALE,
        "method": "local linearization at E1, unit scale, GPMP north approximated by geodetic north",
        "cartography": {k: v for k, v in data.items() if k not in ("coast", "nile")},
    }


if __name__ == "__main__":
    print(encode(report()).decode(), end="")
