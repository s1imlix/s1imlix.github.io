# find_lakes.py
import html
import math
import os
import re
import requests

# has a wikipedia page, 100-200 m wide on average, parking within 300 m, forest within 10 m
QUERY = """
PREFIX osmkey: <https://www.openstreetmap.org/wiki/Key:>
PREFIX osm2rdf: <https://osm2rdf.cs.uni-freiburg.de/rdf#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
PREFIX geof: <http://www.opengis.net/def/function/geosparql/>
SELECT DISTINCT ?lake ?name ?length (geof:centroid(?g) AS ?center) WHERE {
  { SELECT DISTINCT ?lake ?name ?length ?g WHERE {
    ?lake osmkey:natural "water" ; osmkey:name ?name ; osmkey:wikipedia ?wiki ;
          osm2rdf:area ?area ; osm2rdf:length ?length ; geo:hasGeometry/geo:asWKT ?g .
    FILTER(?area >= 50000 && ?area <= 1000000)
    BIND(2 * ?area / ?length AS ?width)
    FILTER(?width >= 100 && ?width <= 200)
    ?parking osmkey:amenity "parking" ; geo:hasGeometry/geo:asWKT ?p .
    FILTER(geof:metricDistance(?g, ?p) <= 300)
  } }
  { ?forest osmkey:natural "wood" } UNION { ?forest osmkey:landuse "forest" }
  ?forest geo:hasGeometry/geo:asWKT ?f .
  FILTER(geof:metricDistance(?g, ?f) <= 10)
}
"""
ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export"

r = requests.post("https://qlever.dev/api/osm-planet", data={"query": QUERY},
                  headers={"Accept": "application/sparql-results+json"}, timeout=180)
if not r.ok:
    exit(r.json()["exception"])  # busy, try again later

lakes = {}
for b in r.json()["results"]["bindings"]:
    lon, lat = map(float, re.findall(r"-?[\d.]+", b["center"]["value"]))
    lakes[b["lake"]["value"]] = (b["name"]["value"], lat, lon, float(b["length"]["value"]))

page = ["<style>body{background:#222} a{display:inline-block;width:300px;margin:4px;color:#fff;font:14px sans-serif}</style>"]
for i, (name, lat, lon, length) in enumerate(sorted(lakes.values()), 1):
    dy = (length / 4 + 100) / 111320
    dx = dy / math.cos(math.radians(lat))
    img = f"{ESRI}?bbox={lon-dx:.5f},{lat-dy:.5f},{lon+dx:.5f},{lat+dy:.5f}&bboxSR=4326&imageSR=3857&size=300,300&format=jpg&f=image"
    page.append(f'<a href="https://www.google.com/maps/@{lat:.5f},{lon:.5f},17z/data=!3m1!1e3" target="_blank">'
                f'<img loading="lazy" width="300" height="300" src="{html.escape(img)}">{i} {html.escape(name)}</a>')

open(os.path.dirname(os.path.abspath(__file__)) + "/lakes.html", "w").write("\n".join(page))
print(len(lakes), "lakes")
