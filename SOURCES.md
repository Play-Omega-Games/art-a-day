# Art a Day: sources and licenses (internal provenance, not shown to families)

| Item | Source | License | Checked |
|---|---|---|---|
| 91 artwork records and images | The Metropolitan Museum of Art Open Access, via the Met Collection API (collectionapi.metmuseum.org, objects endpoint; search moved to /v1.1 on 2026-10-01) | CC0 1.0. Only objects the API marks `isPublicDomain: true`; the build stops on any other | Nov 26, 2026 |
| Look prompts, grown-up note, skip summary | Omega Games, written from the images themselves | CC0 1.0 | Nov 26, 2026 |
| Standards codes (3 entries) | National Core Arts Standards, Visual Arts at a Glance PDF (nationalartsstandards.org). "National Coalition for Core Arts Standards (2014) National Core Arts Standards. Rights Administered by the State Education Agency Directors of Arts Education ... all rights reserved." | Codes only. The standards wording is copyrighted and is not copied into the plan, skills or Library Card (approved by John, Nov 26, 2026) | Nov 26, 2026 |
| Icon (palette, duotone) | Phosphor Icons | MIT | Nov 26, 2026 |

No third-party credits are shown to families beyond the plain statement that the images are public domain from a museum's open access collection. The "See it bigger" link in each daily message goes to the object's page on the museum's site. In the plan, `meta.source`, `meta.license_note` and each work's `license` say only "Public domain (CC0 open access)", with no museum name (Nov 28, 2026); the real source is this file, `meta.source_url`, each work's `object_url` and the curation data.

## Why only the Met
The curriculum plan names the Met and the Art Institute of Chicago (both CC0). On Nov 26, 2026 the Art Institute's API (api.artic.edu) answered this box with a browser challenge, so its records could not be read or checked. Art a Day v1 uses the Met only. The Art Institute can be added in v2 once its API can be read and link-checked.

## Changes at the Met to know about
- Some well-known works now come back `isPublicDomain: false` with no image (for example Claude Monet's Garden at Sainte-Adresse, and every Mary Cassatt and Childe Hassam work this search returned). The plan leaves them out and the build would stop if a chosen work changed this way.
- Several Met paintings found under "Rembrandt" are credited "Style of Rembrandt" or "Follower of Rembrandt". The first pick of four such works was caught by the build and replaced with works the Met credits to Rembrandt (Rembrandt van Rijn). The build now refuses any `artistPrefix`.

## Visual review
All 91 picks, and every candidate on the contact sheets (321 images across 14 artists), were looked at on Nov 26, 2026 for family suitability. Thirteen were set aside for family reasons (see `curation/excluded.tsv`): nudity or partial undress, an execution, a death scene, an adult setting and a bare-chested figure study. One pick is marked medium with a grown-up note: Winslow Homer, The Gulf Stream (a sailor in a damaged boat with sharks). Look prompts describe only what can be seen in each image; none states a fact about the artist or the work.
