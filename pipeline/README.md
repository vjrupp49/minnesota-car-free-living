Pipeline code: ingest, normalize, network, access, score, aggregate, export.

- `ingest/fetch.py` downloads the sources in a state config and checks them against the manifest.
- `sidewalks/` measures how complete OSM sidewalk mapping is (WP0.3, ADR-0004), for Minneapolis and
  St. Paul.
