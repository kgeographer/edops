# Reply to Stephen: locus profiles — draft summary of changes

Draft of 17 Dec 2026 (Opus), for Karl to read, cut and introduce. Answers Stephen's message of 12 Dec. Already said in the 5 Dec email and not repeated here: how the design came about, terms and licence, the "EDOPS describes the geometry it receives" line. Bracketed notes are for Karl.

---

## What's new on the v1 alpha

`/api/profile` now takes a locus. GET is unchanged: one point, one profile, as you have it wired.

- **POST `/api/profile`** with a JSON body of several points for one place:
  `{"points": [[lon, lat], ...], "level": 6 | 8, "name": optional, "explain": optional}`
- **One profile per locus.** EDOPS finds the locus's medoid (the point with the least total distance to the others). The basin holding the medoid is the one the profile describes, and the medoid supplies the point facts (Setting's elevation and ecoregion, the river distances).
- **Points far out are set aside.** Points more than 5 km from the medoid are not used, and are listed in the response with their distance and the reason.
- **Other basins are named.** If the remaining points fall in more than one basin, the profile's Surroundings section ends with one sentence naming the other basin(s) and how their water relates to the profiled one. At a confluence city, such as Koblenz or Khartoum, it says the two basins' water joins in the next basin downstream.
- **The note on measurement** reads, for a locus: "Elevation and distances are measured from the most central of the points given."
- **A `locus` block** on every POST response: points received and distinct, the medoid (with its basin ID), the points used (each with its distance to the medoid and its basin ID), the points set aside, and the other basins (ID, number of points, relation).
- **A POST with a single point returns exactly the GET's profile**, plus the `locus` block. You could send every profile request as a POST, one point or many, and keep one code path.
- Templates are now v27, so `template_version` and the citation say 27 on every profile, GET included. Nothing else in GET responses changed.
- Documented in the API guide and Swagger on the alpha. A worked example (Koblenz) is on the profile examples page and in the WHG tab of Using EDOPS.

Example, Koblenz (seven points, two basins):

```
curl -s -X POST https://edopsv1a.computingplace.org/api/profile \
  -H 'Content-Type: application/json' \
  -d '{"points": [[7.576916,50.34635],[7.57883,50.35357],[7.58401,50.346249],[7.594395,50.353328],[7.595885,50.358468],[7.599486,50.356728],[7.585528,50.368806]], "level": 6}'
```

## Why points, not hulls

Testing six loci from your dev Atlas (Porto, Hamburg, Pittsburgh, Koblenz, Khartoum, Bangor) showed that a hull misdescribes a locus:

- a hull is an area, and `/api/profile` writes profiles for points, which is why tight loci get no profile today;
- the hull weights basins by how the attestations are scattered, not by the place: Koblenz's members split 4 to 3 between two basins, its hull 83 to 17;
- one stray point stretches the hull: at Khartoum an administrative boundary's point gave a third basin a fifth of the hull;
- members at one coordinate, or two points, give a point or a line, which `scope=area` refuses with 422.

Four of the six loci fall in a single basin at Level 8. The two that split (Koblenz, Khartoum) are real straddles at a confluence, split the same way at Level 6 and Level 8, which is why the profile names the other basin instead of picking one silently.

## How a locus request would run on your side

This is a change for you, since tight loci now send a hull and get no profile:

1. POST the points to `/api/profile`.
2. Read `locus.medoid` from the response and request the signature at that point, `scope=basin`, as you do for a single place. The profile and the signature then describe the same basin. For a locus the signature waits on the profile (about 0.3 s); for a single place you can still request both at once.
3. Stop requesting the area signature over the hull.
4. Optional: for a signature of another basin the profile names, use any point from `points_used` that falls in it.

| Case | Profile | Signature |
|---|---|---|
| Place, one location (or several records at one point) | GET at the point, or a one-point POST | `scope=basin` at the point |
| Tight locus | POST with the points | `scope=basin` at `locus.medoid` |
| Loose locus (over your 50 km) | your call | your call |

[Karl: keep or drop the loose-locus row.]

## What depends on the points you send

EDOPS describes the coordinates it receives. The medoid resists one or two stray points; it cannot correct a point set whose make-up is doubtful. Three things are yours to weigh:

- **Which points.** Administrative units (GeoNames A classes, OSM `boundary=administrative`, OHM `place=state`/`country`) contribute a representative point that says nothing about the settlement. In the six loci, every point the 5 km rule set aside, and the only reason for Khartoum's third basin, was such a point. Restricting locus members to settlements and spots (GeoNames P and S, or their equivalents) gives the cleanest result.
- **How many.** There is no limit on the points in a body for now. How many can your recipe put in a locus? EDOPS should probably cap the body at a number that suits it.
- **One point is still best.** A single canonical point per place gives a better profile than any locus.

## Your questions

- **Per member, or per-basin profiles under a hull?** Neither, as above: send the points, get one profile that names the other basins.
- **The 50 km threshold.** It no longer decides anything on the EDOPS side for a tight locus: points are sent as points, and EDOPS sets aside those over 5 km from the medoid.
- **Close homonyms (#375).** Seen from this side, while collecting test loci from the dev Atlas:
  - type carries little weight in the recipe (0.058, against 0.36 for time and 0.29 for location), and the place-class filter isn't part of the recipe by default;
  - an unfiltered search for "buenos aires" doesn't bring the city into the 100 best-scoring candidates of 400 (Mexican settlements fill them; only the province appears, as a singleton);
  - Hamburg, Koblenz and Khartoum each come back as several clusters, not one.

## Smaller items

- **The `no_basin` 404 body.** Thanks for the warning. [Karl: is there a changelog note in the API guide for the v1 error contract? If not, say it goes there.]
- **HYDE version on your modal.** The Temporal section's intro says HYDE 3.4; EDOPS serves HYDE 3.5, as the rest of the modal says.
- **Long Band T spans.** Your client asks for Band T over a record's whole date span (clamped to 0–1998), so a long-attested place gets about 2,000 years: roughly 0.4 MB at Level 8, with time barely affected. EDOPS returns what is asked; how to draw long series is yours. Longer series are the job of the planned Time series tool.
