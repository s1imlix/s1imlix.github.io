# count_lakes.py
import requests

PREFIXES = """
PREFIX osmkey: <https://www.openstreetmap.org/wiki/Key:>
PREFIX osm2rdf: <https://osm2rdf.cs.uni-freiburg.de/rdf#>
PREFIX geo: <http://www.opengis.net/ont/geosparql#>
PREFIX geof: <http://www.opengis.net/def/function/geosparql/>
"""
# each step keeps the ones before it, forest is the last step in find_lakes.py
STEPS = [
    ("name and wikipedia page", """
    ?lake osmkey:natural "water" ; osmkey:name ?name ; osmkey:wikipedia ?wiki ."""),
    ("5-100 ha", """
    ?lake osm2rdf:area ?area .
    FILTER(?area >= 50000 && ?area <= 1000000)"""),
    ("100-200 m wide", """
    ?lake osm2rdf:length ?length .
    BIND(2 * ?area / ?length AS ?width)
    FILTER(?width >= 100 && ?width <= 200)"""),
    ("parking within 300 m", """
    ?lake geo:hasGeometry/geo:asWKT ?g .
    ?parking osmkey:amenity "parking" ; geo:hasGeometry/geo:asWKT ?p .
    FILTER(geof:metricDistance(?g, ?p) <= 300)"""),
]

if __name__ == "__main__":
    body = ""
    for label, part in STEPS:
        body += part
        query = PREFIXES + "SELECT (COUNT(DISTINCT ?lake) AS ?n) WHERE {" + body + "\n}"
        r = requests.post("https://qlever.dev/api/osm-planet", data={"query": query},
                          headers={"Accept": "application/sparql-results+json"}, timeout=180)
        if not r.ok:
            exit(f"{label}: failed, try again later\n{r.text[:300]}")
        print(f"{label}: {r.json()['results']['bindings'][0]['n']['value']}", flush=True)
