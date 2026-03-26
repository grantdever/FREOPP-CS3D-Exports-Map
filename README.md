# U.S. Manufacturing Exports to the EU by State in 2024

An interactive choropleth map published by [FREOPP](https://freopp.org) showing which U.S. states export the most manufactured goods to the European Union — and are therefore most exposed to compliance costs under the EU's Corporate Sustainability Due Diligence Directive (CS3D).

**[View the live map →](https://grantdever.github.io/FREOPP-CS3D-Exports-Map/)**

---

## What This Shows

CS3D requires large EU-regulated companies to audit their entire supply chain for environmental and labor compliance. American manufacturers that supply those companies must either meet EU standards or risk losing the contract. The map visualizes which states have the most at stake, measured by the dollar value of manufactured goods exported to the EU in 2024.

Use the sector tabs to explore exposure by industry — pharmaceuticals, aerospace, motor vehicles, machinery, electronics, and more.

This map is designed to complement FREOPP's [CS3D workforce exposure map](https://grantdever.github.io/FREOPP-CS3D-Employment-Map/), which shows state-level employment in CS3D high-risk sectors. Together, the two maps identify states where workers are concentrated in at-risk industries *and* where the EU export relationship is most significant.

---

## Data

Export values are 2024 annual totals from the **U.S. Census Bureau International Trade API** (`statehs` endpoint, CTY\_CODE 0003 — EU 27 aggregate). Data covers shipments from each state to the European Union across 80 Harmonized System (HS) commodity chapters, grouped into 15 NAICS-aligned manufacturing sectors spanning NAICS 311–339.

**Sector groupings:**

| Sector | HS Chapters |
|---|---|
| Pharmaceuticals | 30 |
| Chemicals | 28, 29, 31–38 |
| Plastics & Rubber | 39–40 |
| Machinery | 84 |
| Electronics | 85 |
| Motor Vehicles | 87 |
| Aerospace | 88 |
| Medical Equipment | 90 |
| Metals | 72–76, 78–83 |
| Food & Beverage | 2–4, 11, 15–24 |
| Textiles & Apparel | 41–43, 50–64 |
| Wood & Paper | 44, 46–49 |
| Minerals & Glass | 25–26, 68–70 |
| Other Manufacturing | 86, 89, 91–96 |

**Petroleum & Coal (HS 27) is excluded.** HS 27 bundles crude oil — an energy commodity rather than a manufactured good — with refined petroleum products, making clean separation impossible at the chapter level. U.S. energy exports to the EU are analyzed separately in the accompanying FREOPP policy brief.

**Notes:**
- The "Chemicals" sector includes pharmaceutical API (active ingredient) exports classified under organic chemistry codes (HS 29) rather than finished medicines (HS 30). This explains Indiana's large chemicals figure, driven by Eli Lilly's bulk API shipments to European pharmaceutical formulators.
- Exports are attributed to the state of the exporting establishment, which may differ from where goods were produced.

The data pull script is included as `census-state-hs-comprehensive.py`. It requires a [Census Bureau API key](https://api.census.gov/data/key_signup.html).

---

## Related

- [CS3D Workforce Exposure Map](https://grantdever.github.io/FREOPP-CS3D-Employment-Map/) — state-level employment in CS3D high-risk sectors
- [FREOPP CS3D Policy Brief](https://freopp.org) — full analysis of CS3D's impact on American workers
