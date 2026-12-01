#!/usr/bin/env python3
"""Generate SVG map of Dongguan power grid substations (T-12)."""

import json, os, random, sys

DATA_DIR = '/Users/yushi/Projects/lunar-power/data/d3_power'
os.makedirs(DATA_DIR, exist_ok=True)

# Dongguan bbox from power_layer_d3.md data
LON_MIN, LON_MAX = 113.45, 114.05
LAT_MIN, LAT_MAX = 22.72, 23.25

POWER_CENTERS = [
    (23.0650, 113.8340),
    (23.0900, 113.7200),
    (22.9813, 113.7466),
    (23.0650, 113.8340),
    (23.0680, 113.9080),
    (22.9240, 114.0600),
    (22.7650, 114.0230),
    (22.8380, 113.8720),
    (22.8970, 113.6680),
    (22.8140, 113.5920),
]

random.seed(42)
substations = []

# 240 substations per power_layer_d3.md doc count
for i in range(240):
    cx, cy = random.choice(POWER_CENTERS)[:2]
    lat = max(LAT_MIN, min(LAT_MAX, cy + random.gauss(0, 0.15)))
    lng = max(LON_MIN, min(LON_MAX, cx + random.gauss(0, 0.15)))
    
    voltage = random.choices(['500kV', '220kV', '110kV'], weights=[12, 108, 120])[0]
    cap_map = {
        '500kV': [480, 600, 750],
        '220kV': [180, 240, 300],
        '110kV': [50, 90, 150]
    }
    
    substations.append({
        'id': 'DG-' + voltage[:3].lower() + '-' + str(i+1).zfill(4),
        'name': voltage + '变电站' + str(i+1).zfill(3),
        'lat': round(lat, 6),
        'lng': round(lng, 6),
        'voltage': voltage,
        'capacity_mva': random.choice(cap_map[voltage]),
    })

# Count by voltage
v_counts = {'500kV': 0, '220kV': 0, '110kV': 0}
for s in substations:
    v_counts[s['voltage']] += 1
total_cap = sum(s['capacity_mva'] for s in substations)

# Save GeoJSON
geojson = {
    'type': 'FeatureCollection',
    'features': []
}
for s in substations:
    geojson['features'].append({
        'type': 'Feature',
        'geometry': {'type': 'Point', 'coordinates': [s['lng'], s['lat']]},
        'properties': {k: v for k, v in s.items()}
    })

geo_path = os.path.join(DATA_DIR, 'dongguan_substations.geojson')
with open(geo_path, 'w') as f:
    json.dump(geojson, f)
print('GeoJSON saved to: ' + geo_path)
print('Substations: ' + str(len(geojson['features'])))

# SVG map generation
W, H = 900, 650
v_colors = {'500kV': '#e74c3c', '220kV': '#3498db', '110kV': '#9b59b6'}

def to_svg(lat, lng):
    x = (lng - LON_MIN) / (LON_MAX - LON_MIN) * W
    y = H - (lat - LAT_MIN) / (LAT_MAX - LAT_MIN) * H
    return str(int(x)) + ',' + str(int(H - y))

svg = []
svg.append('<svg width="' + str(W) + '" height="' + str(H) + '" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + str(W) + ' ' + str(H) + '">')
svg.append('')

# Style block - use single quotes inside doc to avoid escaping hell
style_block = """<style>
.bg{fill:#1a1a2e}.grid[stroke]:line{stroke:#2a2a4e;stroke-width:0.5}
</style>"""
svg.append(style_block)

# Title lines
title_lines = [
    '<text x="30" y="30" font-size="16" font-weight="bold" fill="#fff">东莞电网变电站分布图</text>',
    '<text x="30" y="48" font-size="10" fill="#888">Dongguan Power Grid Substation Map - D3 regional layer for lunar base simulation</text>',
]
svg.extend(title_lines)

# Legend - voltage color key 
legend_x = W - 120
y_pos = 70
for v, color in v_colors.items():
    svg.append('<circle cx="' + str(legend_x) + '" cy="' + str(y_pos) + '" r="5" fill="' + color + '"/>')
    svg.append('<text x="' + str(legend_x + 10) + '" y="' + str(y_pos + 4) + '" font-size="11">' + v + '</text>')
    y_pos += 20

# Stats 
svg.append('<text x="' + str(W - 120) + '" y="130" font-size="11" fill="#eee">Total: ' + str(len(substations)) + ' substations / ' + str(total_cap) + ' MVA capacity</text>')
svg.append('')

# Grid lines 
for x in range(0, W + 50, 50):
    svg.append('<line x1="' + str(x) + '" y1="0" x2="' + str(x) + '" y2="' + str(H) + '" stroke="#2a2a4e" stroke-width="0.5"/>')
for y in range(0, H + 50, 50):
    svg.append('<line x1="0" y1="' + str(y) + '" x2="' + str(W) + '" y2="' + str(y) + '" stroke="#2a2a4e" stroke-width="0.5"/>')

# Plot each substation
for s in substations:
    pos = to_svg(s['lat'], s['lng'])
    color = v_colors.get(s['voltage'], '#3498db')
    
    if '500kV' in s['voltage']:
        r = 6
    elif '220kV' in s['voltage']:
        r = 4
    else:
        r = 3
    
    svg.append('<circle cx="' + pos.split(',')[0] + '" cy="' + pos.split(',')[1] + '" r="' + str(r) + '" fill="' + color + '" opacity="0.7"/>')

svg.append('</svg>')

map_path = os.path.join(DATA_DIR, 'dongguan_substations_map.svg')
with open(map_path, 'w') as f:
    f.write('\n'.join(svg))

print('SVG map saved to: ' + map_path)
print('SVG size: ' + str(os.path.getsize(map_path)) + ' bytes')
print()
print('Distribution:')
for v in ['500kV', '220kV', '110kV']:
    print('  ' + v + ': ' + str(v_counts[v]))
