"""Find a customer's built site in a retained game without starting Civ.

The endpoint census covers mapped neighbors. This audit also finds a district
elsewhere in the city. It cross-checks the November XP2 save layout against
the live census for that save before using it to interpret a placement.
"""
import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path
import re
import sqlite3
import struct
import zlib

from full_game_results import quarter_rows


def payload(path):
    # Civ writes the zlib stream in 64 KiB pieces separated by 4-byte lengths.
    # See https://github.com/NilAndNone/codex-hl-civ6/blob/main/docs/save-file-format.md
    data = path.read_bytes()
    start = data.index(b'\x78\x9c', data.rindex(b'MOD_TITLE'))
    end = data.rindex(b'\x00\x00\xff\xff') + 4
    blocks = (data[i:min(i + 65536, end)] for i in range(start, end, 65540))
    return zlib.decompressobj().decompress(b''.join(blocks))


def inspect(folder, map_path, database, player, city, center, host, target):
    world = json.loads(gzip.decompress(map_path.read_bytes()))
    width = world['width']
    plots = {p['index']: p for p in world['plots']}
    turn = json.loads((folder / 'protocol.json').read_text())['turn']
    raw = payload(folder / 'endpoint.Civ6Save')
    with sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True) as db:
        hashes = dict(db.execute("SELECT Type, Hash FROM Types WHERE Kind='KIND_DISTRICT'"))
    packed = struct.Struct('<iii')
    built = defaultdict(set)
    # A serialized district contains X, Y, native city ID, then the district's
    # type hash. The current layout also has a 32-bit 15 at hash offset -20.
    # The meaning of 15 is unknown. Use it solely to distinguish district
    # records from other occurrences of the type in the same save.
    for name, key in hashes.items():
        token = re.escape(struct.pack('<i', key))
        for match in re.finditer(token, raw):
            offset = match.start()
            if offset < 20 or raw[offset - 20:offset - 16] != b'\x0f\0\0\0':
                continue
            x, y, owner_city = packed.unpack_from(raw, offset - 12)
            if 0 <= x < width and 0 <= y < world['height'] and owner_city >= 0:
                built[y * width + x, name].add(owner_city)

    known = {}
    for quarter in quarter_rows(folder / f'full-census-{turn}.json'):
        name = 'DISTRICT_CSC_' + quarter['profile'] + '_QUARTER'
        known[quarter['plot'], name] = quarter['city']
        for plot, district, _, _ in quarter['customer_hosts']:
            known.setdefault((int(plot), district), None)
    if not known or any(len(built[key]) != 1 or (c is not None and c not in built[key])
                        for key, c in known.items()):
        raise ValueError('Saved district layout disagrees with the in-game endpoint census')
    # Native city IDs repeat across players. Restrict the result to this
    # city's radius, and require a separate saved map observation containing
    # the same player, coordinates and district. Some fogged observations
    # omit districts; only return affirmative matches.
    def owner_observed(index, district):
        xy = struct.pack('<iii', index % width, index // width, hashes[district])
        return any(m.start() >= 8 and struct.unpack_from('<i', raw, m.start() - 8)[0] == player
                   for m in re.finditer(re.escape(xy), raw))

    def workable_radius(origin):
        radius = {origin}
        for _ in range(3):
            radius |= {n for p in radius for n in plots[p]['neighbors']}
        return radius

    centers = [p for p in workable_radius(target) if built[p, 'DISTRICT_CITY_CENTER'] == {city}
               and owner_observed(p, 'DISTRICT_CITY_CENTER')]
    if len(centers) != 1 or (center is not None and centers != [center]):
        raise ValueError('Cannot verify the unique owner and city center for this target')
    center = centers[0]
    sites = [p for p in sorted(workable_radius(center)) if city in built[p, host] and owner_observed(p, host)]
    def describe(p):
        nearby = {n: district for n in plots[p]['neighbors'] for district in hashes if built[n, district]}
        return dict(plot=p, river=plots[p]['river'], endpoint_neighbors=nearby)
    return dict(census_plots_verified=len(known), city_center=center, proposed=describe(target),
                observed_customer_sites=[describe(p) for p in sites])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('folder', 'map', 'database'):
        parser.add_argument(name, type=Path)
    for name in ('player', 'city'):
        parser.add_argument(name, type=int)
    parser.add_argument('--center', type=int, help='Independently known city center to cross-check')
    parser.add_argument('host')
    parser.add_argument('target', type=int)
    args = parser.parse_args()
    print(json.dumps(inspect(args.folder, args.map, args.database, args.player,
                             args.city, args.center, args.host, args.target), indent=2))
