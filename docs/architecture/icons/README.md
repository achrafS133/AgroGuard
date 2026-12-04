# Architecture icons

SVG logos used in README and pipeline diagrams (`agroguard-*.svg`).

| File | Source |
|------|--------|
| Most `*.svg` | [Simple Icons](https://simpleicons.org/) (MIT) — fetched once into this repo |
| `fao.svg`, `sentinel.svg`, `etci.svg`, `json.svg`, `adf.svg`, `worldbank.svg` | Project badges (no trademark) |

**Why local files?** GitHub sanitizes SVG and **does not load external CDN images** inside diagrams, which caused broken icons on the README. Relative paths like `icons/databricks.svg` render correctly on github.com.