# AI-assisted drafting and validation log

## Prompt used

**Task:** Draft a concise decision report from the verified table below; do not calculate or infer additional metrics.

**Context:** This is a simulated 28-day delivery SLA diagnostic for a weekly review. Verified values: overall compliance 79.01% against an 80% target; inclusive `<= 10` rule, strict `< 10` comparison 57.75%; first 7 days 80.97%, last 7 days 76.14%; city rates Mumbai 79.89%, Bengaluru 78.14%; cluster rates Whitefield 72.63%, Thane 85.03%; lowest cells Whitefield - Lunch 42.63% (n=251), Andheri - Evening 48.49% (n=332), Koramangala - Evening 59.54% (n=304); Fruits & Vegetables 62.40%, next-lowest category Household 81.63%; Andheri - Evening mean 11.95 minutes, median 11, SD 3.71; Whitefield - Lunch median 11, SD 1.82. Data are simulated and contain no causal variables.

**Constraints:** At most 350 words; use the required labelled sections; recommend only actions tied to named cells/clusters/categories; state “cause unknown” when the data cannot explain a result; compare explicitly named periods; mention daily sample sizes are about 200 and noisy; do not recompute or claim statistical significance.

**Format:** Markdown with Headline, Audience and timeline, Data source and period, Decision required, What we found, Evidence, Recommendation, Next steps, and Limitations.

## First-draft review and prompt changes

The first AI draft contained these issues, which were removed before the submitted report:

1. **Invented cause:** “Andheri’s evening misses are caused by rider shortages.” No rider-supply field exists. **Prompt change:** added “Data are simulated and contain no causal variables” and “state ‘cause unknown’ when the data cannot explain a result”; revised the sentence to a targeted roster review, cause unknown.
2. **Vague comparison:** “Performance worsened recently.” That omitted the comparison windows and magnitude. **Prompt change:** required comparisons to name both periods and use only the verified figures; replaced it with “last 7 days 76.14%, 4.83 points below the first 7 days (80.97%).”
3. **Mean used where the median was more useful:** The initial wording led with the Andheri mean alone despite a right-tailed distribution. **Prompt change:** explicitly supplied the cell medians and asked for median alongside mean/SD; the final report names mean 11.95, median 11, and SD 3.71.

## Validation note

- **Title:** Blinkit Delivery SLA Diagnostic — One-page decision report
- **Sources:** `blinkit_sla.db`; SQL in `02_aggregation_joins.sql`, `03_segments.sql`, and `04_trend.sql`; the five Part B CSV exports; `sla_statistics.xlsx`.
- **AI usage:** This chat assistant drafted report language using the verified values in the prompt above; it was not asked to calculate metrics.
- **Manual checks performed:** Re-ran the deterministic generator and CSV exporter; checked database table/status totals, KPI boundary calculations, all 24 ranked cells, daily/category CSV row counts and values, focus-cell sample sizes, and the three spreadsheet checkpoints against the source CSVs.
- **Changes made:** Replaced causal wording with “cause unknown”; specified exact comparison periods and percentage-point differences; added median and dispersion context; tied each action to a named segment.
- **Analysis limits:** Simulated observations only; no operational causal features or intervention data. Daily samples are roughly 200 delivered orders, and the spreadsheet's 95% intervals refer to mean delivery minutes, not SLA compliance.
