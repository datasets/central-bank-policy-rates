Central banks are raising interest rates again. Of the 38 central banks in this dataset that are still reporting, 20 raised their rate over the year to their latest figure (mostly mid-December 2026) and 10 cut it. The US Federal Reserve, the European Central Bank and the Bank of England all moved back up in 2026 after cutting through 2024 and 2025, and Japan's rate reached 1.25%, its highest since 1995. This dataset gives the policy rate of 48 central banks and the ECB, every day and every month, from as early as 1945, compiled by the Bank for International Settlements.

## What stands out

- **2026 turned from cuts to rises.** The Fed raised its rate twice, in September and December, to a 4.00-4.25% range; the ECB raised in June and September, to 2.5%; the Bank of England raised in November, back to 4%, where it was a year earlier.
- **Japan's rate is the highest in 30 years.** The Bank of Japan has raised from below zero in early 2024 to 1.25% in September 2026, a level last seen in 1995.
- **Rates are far apart.** Türkiye's is 36% and Russia's 14%; Switzerland's is zero.
- **The peaks were around 1980, and in 1992.** The Fed's rate was 22% at the end of 1980 and the Bank of England's 17% in 1979-80. Defending the krona in September 1992, Sweden's central bank set its rate at 500% for two days.

## Data

- `data/monthly.csv`: BIS's monthly series, the rate at the end of each month, one row per country and month (about 25,000 rows).
- `data/daily.csv`: the rate on each day BIS reports, one row per country and day (about 640,000 rows, 17 MB). Some countries' series cover every calendar day, others working days only.
- `data/latest.csv`: for the 38 central banks still reporting, the latest rate, the rate a year earlier and the date of the last change.

Rates are per cent a year. Where a central bank sets a range, as the Fed does, BIS gives the midpoint (4.125% for 4.00-4.25%). Each country's series starts when BIS's records do, from 1945 for several European countries, 1954 for the US and the 1990s for many emerging economies. The euro members' own rates end in 1998 (Greece 2000, Croatia 2022) and continue as the euro area's. What counts as "the policy rate" has changed over time in some countries; BIS's notes on each series are on the [BIS Data Portal](https://data.bis.org/topics/CBPOL).

## Source and licence

Bank for International Settlements, [Central bank policy rates](https://data.bis.org/topics/CBPOL) (dataflow WS_CBPOL), from its [bulk download](https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip). The [BIS terms](https://data.bis.org/help/legal) allow unrestricted use provided the BIS is cited as the source; use must not imply BIS endorsement, and a commercial product must not charge extra for including the statistics. We label the package CC-BY-4.0 to match. Please credit the Bank for International Settlements.

## Upkeep

Updated weekly by a scheduled job (`scripts/build.py`), which downloads the BIS file and rebuilds the three CSVs. `datapackage.json` records the latest date and the checksum of the file fetched.
