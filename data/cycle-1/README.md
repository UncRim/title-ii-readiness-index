# Title II Readiness Index, Cycle 1: public data

Data behind Report TRI-2026-01, *Most U.S. public college and local government home pages fail an automated accessibility check*.

- **File:** `readiness-results-public.json` (400 rows, one per sampled site)
- **Scan:** November 16, 2026, scanner version 0.2.0, axe-core 4.14.0, WCAG 2.0 and 2.1 Level A and AA rules
- **Sample:** 100 sites in each of four groups, random seed 2026
- **License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite the report.
- **Recompute every figure:** `python3 recompute.py readiness-results-public.json` (Python standard library only)

## What was removed

Site names, web addresses, internal site identifiers and error text are not in this file. Ids are random and rows are shuffled within each group, so a row cannot be matched to a site. The report names no site, and this file is not meant for ranking or naming institutions. A private file with site names is kept and not published. Sites can opt out; see the project page.

## Top-level fields

| Field | Meaning |
| --- | --- |
| `meta` | Run id, settings (sites per group, seed, delay), a one-line summary and a note |
| `reach` | One row per group: sampled, scanned, unreachable (by cause), error or block page, skipped by robots.txt |
| `results` | One record per sampled site |

## Fields in each record

| Field | Meaning |
| --- | --- |
| `id` | Random 12-character id. Not derived from the site |
| `stratum` | Group: `public_4yr`, `public_2yr`, `city_town` or `county` |
| `state` | Two-letter state or territory code |
| `status` | `ok` (tested), `unreachable`, `http_error` or `robots_disallowed` |
| `failure_kind` | For unreachable sites: `dns`, `tls` or `timeout` |
| `http_status` | HTTP status of the final response, when there was one |
| `scanned_on` | Date of the scan in **UTC**. The run started at 4:23 pm Central on November 16 and ended after midnight UTC, so 261 records show 2026-11-16 and 139 show 2026-11-17 |
| `scanner_version`, `axe_version` | Versions used for the record |
| `attempts` | Each load attempt and its outcome |
| `violations` | Rules axe-core reported as failures: `id`, `impact`, `tags`, `nodes` (number of elements) |
| `incomplete` | Items axe-core marked as needing human review. Not counted as failures |
| `h1_count`, `heading_count`, `heading_skips` | Heading signals |
| `link_count`, `vague_links` | Link signals |
| `has_lang` | Whether the page declares a language |
| `reading_grade` | Reading grade level of the page text, when there is enough text |

## Notes

- A tested page counts as failing if `violations` is not empty. A page counts once per rule.
- The sample can be re-drawn from the seed and the two federal input lists (IPEDS HD2024 and the CISA .gov list), but rows in this file do not follow that order.
- Results are a one-day snapshot of home pages from one computer in the United States.
