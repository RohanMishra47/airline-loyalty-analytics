# Findings: Airline Loyalty Program Analytics

This document answers the five business questions behind the project using the cleaned dataset (16,737 members; 391,014 monthly flight-activity records covering 2017-2018). Cleaning decisions are in [cleaning_log.md](cleaning_log.md).

**How to read this document**
- Every finding is an **association**, not a causal estimate.
- CLV (Customer Lifetime Value) is defined in the data dictionary as the total invoice value of all flights a member has booked. It is a historical measure of spend. CLV figures are reported in the dataset's own units.
- Medians are reported alongside means for CLV because the distribution is heavily right-skewed.

---

## Summary of Answers

| Question | Short answer |
|----------|--------------|
| **Q1. What drives CLV?** | Loyalty tier. Aurora > Nova > Star on both mean and median CLV, and the differences are statistically significant. Education, province, marital status, and enrollment type have only modest effects. |
| **Q2. Who is likely to churn?** | Members in their first 12 months (31.2% churn) and members with low flight activity. CLV and salary do not predict churn. |
| **Q3. How does activity trend?** | Strong summer seasonality, 27.9% year-over-year growth in 2018, and a step change beginning in May 2018. |
| **Q4. Is the 2018 Promotion better?** | Comparable CLV and churn to Standard, but a much more engaged cohort. The data supports association only. |
| **Q5. Which provinces are over/under-indexed?** | Ontario, British Columbia, and Quebec dominate member count and churned value. Average CLV differs little by province. City-level analysis was not completed. |

---

## Q1. What drives Customer Lifetime Value?

### Loyalty tier is the strongest differentiator

| Loyalty Card | Members | Mean CLV | Median CLV |
|--------------|--------:|---------:|-----------:|
| Aurora | 3,429 | 10,673 | 8,140 |
| Nova | 5,671 | 8,046 | 5,799 |
| Star | 7,637 | 6,742 | 4,787 |

![CLV by loyalty card](../plots/eda/clv_by_loyalty_card_boxplot.png)

**Statistical tests**
- **Kruskal-Wallis** (all three tiers): H = 2,204.9, p < 0.001. At least one tier differs from the others.
- **Mann-Whitney U** (Star vs Nova): U = 16,662,169.5, p < 0.001. Star and Nova differ significantly. A randomly chosen Nova member has a higher CLV than a randomly chosen Star member about **61.5%** of the time (U divided by the number of Star-Nova pairs gives 0.385; 0.5 would mean no difference).

**Observations**
- Aurora members have the highest average CLV in **every province**. Geography has a secondary effect within a tier (for example, Aurora members in New Brunswick average 12.3k versus 10.2k in Alberta).
- Star is the largest tier (7,637 members, more than double Aurora's 3,429) but has the lowest average CLV.
- High-value members exist in every tier. The highest individual CLV (about 83k) belongs to a Star member, and all three tiers have outliers above 70k.
- The tier distributions overlap heavily despite the significant difference. Nova's median is about 21% above Star's, a meaningful but not dramatic gap. With roughly 16,700 members, even small differences test as significant, so the size of the gap matters more than the p-value.

> **Note:** The data dictionary lists the tier order as Star > Nova > Aurora, which is the reverse of the CLV order observed here. This analysis treats the tiers as labels and does not assume a hierarchy. <!-- VERIFY: confirm the intended tier hierarchy. -->

### Other segments show only modest differences

| Segment | Highest average CLV | Lowest average CLV | Comment |
|---------|--------------------|--------------------|---------|
| **Education** | Bachelor (8.2k) | Master (7.4k) | Medians are similar across groups (roughly 5-6k). Doctor (734 members) and Master (508) are small samples versus Bachelor (10,475). |
| **Province** | Quebec (8.16k), New Brunswick (8.15k) | Yukon (6.77k) | Differences are small relative to tier. Yukon and PEI have very few members. |
| **Marital status** | Divorced (8.2k), Married (8.1k) | Single (7.7k) | Married members are the largest segment. |
| **Enrollment type** | 2018 Promotion (8,047) | Standard (7,985) | Difference is under 1%. |

![CLV by education](../plots/eda/clv_by_education_boxplot.png)

The lower outlier ceiling for Master's degree holders (about 31k) most likely reflects their small sample size, not a lower propensity for high spend.

### CLV is unrelated to activity and salary

In the correlation matrix, CLV has |r| of 0.02 or less with every other variable (including flights, distance, points, tenure, and salary), and salary has |r| of 0.05 or less with everything. This is surprising given that CLV is defined as invoice value for booked flights, and is worth keeping in mind before using CLV to prioritize customers.

![Correlation matrix](../plots/eda/correlation_heatmap.png)

### Recommendations

1. **Use loyalty tier as the primary value segmentation.** It is the only attribute tested that separates CLV meaningfully.
2. **Do not merge Star and Nova on the basis of this data.** They are statistically distinct.
3. **Deprioritize education, marital status, and province in value-based targeting.** They add little over tier.
4. **Review high-CLV members sitting in lower tiers** (for example, CLV above 20k in Star or Nova) for retention outreach or tier review. First confirm how tiers are assigned; if tiers are earned through past spend, CLV may be a result of tier, not a driver of it.
5. **Validate the CLV definition** before using it for prioritization, given its lack of correlation with activity.

---

## Q2. Which customers are churn risks?

Overall, **2,067 of 16,737 members (12.35%)** have cancelled.

### Churn falls steeply with tenure

| Tenure | Churn rate |
|--------|-----------:|
| 0-12 months | 31.23% |
| 13-24 months | 10.86% |
| 25-48 months | 7.45% |
| 49+ months | 2.07% |

![Churn by tenure](../plots/eda/churn_by_tenure.png)

First-year members churn at nearly three times the rate of second-year members and about fifteen times the rate of members with more than four years of tenure.

> **Caveat:** For churned members, tenure ends at cancellation; for active members, it ends at their last observed activity month. Early cancellation therefore produces short tenures by construction, so read this curve as descriptive. It shows when churn happens, not that tenure protects members.

### Engaged members stay; high-value members are not safer

| Metric (average per member) | Active | Churned |
|-----------------------------|-------:|--------:|
| Total flights | 33.3 | 10.1 |
| Distance (km) | 49.8k | 15.3k |
| Points accumulated | 51.9k | 17.0k |
| CLV | 7,969 | 8,132 |

Correlation with churn: total flights (-0.45), distance (-0.44), points (-0.38), tenure (-0.30), CLV (0.01), salary (0.00).

- Flight intensity is strongly tied to retention. Value is not: churned members had slightly *higher* average CLV than active members, so members can generate substantial value before cancelling.
- Flights, distance, and points are near-duplicates of each other (r = 0.93-0.97), so they should not be used together in a model.

> **Caveats**
> - Churned members have a shorter observation window, so lower totals are partly mechanical. A rate such as flights per tenure month would be a cleaner churn signal and has not yet been computed.
> - The `active_months` metric behaves unexpectedly (negatively correlated with flights and points, no relationship with churn) and its definition has not been audited. Findings that rely on it, including this section's comparisons across groups, should be treated as tentative. <!-- VERIFY: audit active_months before publishing. -->

### Geography: rate versus dollar exposure

| Province | Members | Churned | Churn rate | CLV of churned members | % of churned CLV |
|----------|--------:|--------:|-----------:|-----------------------:|-----------------:|
| Ontario | 5,404 | 674 | 12.47% | 5,538,799 | 32.95% |
| British Columbia | 4,409 | 522 | 11.84% | 4,182,123 | 24.88% |
| Quebec | 3,300 | 413 | 12.52% | 3,464,720 | 20.61% |
| Alberta | 969 | 122 | 12.59% | 924,423 | 5.50% |
| Manitoba | 658 | 100 | 15.20% | 871,352 | 5.18% |
| New Brunswick | 636 | 67 | 10.53% | 546,928 | 3.25% |
| Nova Scotia | 518 | 58 | 11.20% | 435,666 | 2.59% |
| Saskatchewan | 409 | 50 | 12.22% | 408,463 | 2.43% |
| Newfoundland | 258 | 38 | 14.73% | 257,689 | 1.53% |
| Prince Edward Island | 66 | 11 | 16.67% | 95,657 | 0.57% |
| Yukon | 110 | 12 | 10.91% | 82,563 | 0.49% |
| **Total** | **16,737** | **2,067** | **12.35%** | **16,808,383** | **100%** |

![Churn by province](../plots/eda/churn_by_province.png)

- Churn rates cluster between 10.5% and 15.2% for all but the smallest province. **PEI's 16.67% rests on 11 churned members out of 66** and accounts for 0.57% of churned value.
- **Ontario, British Columbia, and Quebec account for 1,609 of 2,067 churned members (77.8%) and 78.4% of churned CLV** (13.19M of 16.81M).
- **Manitoba** combines a high rate (15.20%) with a reasonable sample (658 members), making it the clearest regional hotspot.
- Tenure is a far stronger churn signal than geography: first-year churn (31.2%) dwarfs the spread across provinces.

### Recommendations

1. **Focus retention on the first 12 months.** Onboarding and early-engagement programs target the stage where churn is highest.
2. **Build early-warning flags on activity rates** (for example, flights per tenure month), not raw totals or CLV.
3. **Weight retention spending by value exposure.** Ontario, British Columbia, and Quebec hold about 78% of churned value. As an illustration, using historical CLV, a one-point churn reduction in Ontario protects about 444k of CLV versus about 5.7k in PEI.
4. **Investigate Manitoba** (service, routes, and competition) where churn rate and scale coincide.
5. **Avoid PEI-specific programs** based on rank alone given the sample size.

---

## Q3. How does flight activity trend across 2017-2018?

### Seasonality and growth

| Quarter | 2017 flights | 2018 flights | YoY growth |
|---------|-------------:|-------------:|-----------:|
| Q1 | 44,818 | 46,522 | +3.8% |
| Q2 | 57,643 | 77,020 | +33.6% |
| Q3 | 66,727 | 92,778 | +39.0% |
| Q4 | 54,074 | 69,226 | +28.0% |
| **Year** | **223,262** | **285,546** | **+27.9%** |

![Quarterly flights](../plots/eda/quarterly_flight_trends.png)

- 2018 outperformed 2017 in **every month**.
- Both years peak in **June-August**; July is the busiest month (about 64,200 flights across both years combined). December is a secondary peak driven by holiday travel, and January-February are the troughs.
- Q3 was about 49% above Q1 in 2017 and roughly double Q1 in 2018.

![Monthly flights 2017 vs 2018](../plots/eda/monthly_flight_trends.png)

### Growth steps up in May 2018

Year-over-year growth was only 1-7% from January to April 2018, then jumped to **46.3% in May**, staying at 43-44% through August, easing to about 25-26% in autumn, and rising to 31.9% in December.

![YoY monthly growth](../plots/eda/yoy_monthly_growth.png)

The jump begins the month after the Feb-Apr 2018 promotion window closed, which is consistent with the promotion cohort contributing to growth (see Q4). This is a timing association; the dataset has no campaign spend or channel detail.

### Points accumulation outpaced flights

| Period | Total flights | Total points | Points per flight |
|--------|--------------:|-------------:|------------------:|
| 2017 | 224K | 334M | ~1,490 |
| 2018 | 286K | 462M | ~1,615 |
| 2018 Q1 / Q2 / Q3 / Q4 | 47K / 77K / 93K / 69K | 71M / 126M / 154M / 111M | 1,511 / 1,636 / 1,656 / 1,609 |

Points grew about 38% in 2018 versus 28% for flights. Points per flight was stable around 1,490 through 2017 and Q1 2018, then rose to roughly 1,610-1,660 from Q2 2018 onward. <!-- VERIFY: figures in this table come from rounded totals (K/M); recompute from the database for exact values. -->

### By segment

- **Loyalty tier:** flights per active month are virtually identical (Aurora 1.32, Nova 1.31, Star 1.30). Tier does not separate how often members fly, so Aurora's higher CLV must come from something else, such as spend per flight or fare mix. That explanation is a hypothesis and has not been tested.
- **Enrollment type:** see Q4.

> **Caveat:** per-active-month figures depend on the unaudited `active_months` definition (see Q2).

### Recommendations

1. **Plan operational capacity around the summer peak.** Q3 volume in 2018 was about double Q1.
2. **Review the points liability.** Points issued grew about 38% in 2018 with a higher points-per-flight rate; finance should confirm the impact on unredeemed-points liabilities.
3. **Target the Q1 trough** with off-peak incentives (for example, winter double-points offers).
4. **Do not use "fly more often" as the tier-upgrade criterion.** Flight frequency does not differ by tier; spend- or distance-based milestones would align better with where tier value appears.

---

## Q4. Is the 2018 Promotion acquiring better customers?

The promotion was a niche channel: **5.8% of members enrolled through it versus 94.2% through Standard enrollment**.

| Metric | 2018 Promotion | Standard |
|--------|---------------:|---------:|
| Average CLV | 8,046.51 | 7,985.35 |
| Churn rate | 11.84% | 12.38% |
| Average flights | 46.2 | 29.4 |
| Average distance (km) | 69.4k | 44.1k |
| Average active months | 11 | 24 |
| Flights per active month | 4.2 | 1.2 |

![Average CLV by enrollment type](../plots/eda/enrollment_clv.png)
![Engagement by enrollment type](../plots/eda/enrollment_engagement.png)

- **Value and retention are comparable.** CLV differs by under 1% and churn by 0.54 percentage points, so the promotion neither improved nor harmed retention at this level of analysis.
- **Engagement is much higher.** Promotion members flew about 3.5 times as often per active month and logged more total flights despite far fewer observed months.
- **The promotion cohort is small but active.** As a rough, untested estimate, about 970 members (5.8% of the base) at about 46 flights each is on the order of 45K flights, which is large relative to the roughly 62K-flight increase in 2018. Excluding promotion members from the 2018 monthly series would test directly how much of the growth they account for.

> **Interpret with care**
> - The promotion cohort was only observable from 2018 onward (about 11 months at most) while Standard members have up to 24, so the cohorts are not tenure-matched. First-year churn is the highest at any stage (31%), so the churn comparison is not like-for-like.
> - The dataset has no campaign spend, targeting, or incentive details, so these results show association, not that the promotion caused higher engagement.
> - Per-active-month figures depend on the unaudited `active_months` metric.

### Recommendations

1. **Break down what the promotion offered** (incentive, audience, channel) before scaling it, since the dataset cannot show this.
2. **Re-run the churn comparison at matched tenure** and monitor the promotion cohort over a longer window to see whether engagement persists after any introductory incentives.
3. **Treat enrollment type as a behavioral segment** alongside loyalty tier, since it separates engagement where tier does not.

---

## Q5. Which provinces are over- or under-indexed?

- **Member count is concentrated:** Ontario (5,404), British Columbia (4,409), and Quebec (3,300) together hold about 71% of members and about 78% of churned CLV.
- **Average CLV differs little by province** (from 6.77k in Yukon to 8.16k in Quebec), so no large province stands out as over- or under-indexed on value per member. Differences in the smallest provinces should be read cautiously.
- **Churn is the main regional differentiator:** Manitoba (15.20%) and Newfoundland (14.73%) run above the 12.35% average on meaningful sample sizes.
- **Not completed:** city-level analysis and a full revenue-share versus member-share index by province.

---

## Data Quality and Methodology Notes

| Topic | Note |
|-------|------|
| Duplicates | 1,922 exact duplicate rows removed from flight activity (392,936 to 391,014) |
| Salary | Missing and negative salaries are flagged, not altered or imputed |
| Postal codes | 1,735 invalid postal codes set to `NULL` and flagged |
| Churn | `Is_Churned` = a cancellation date is present |
| Tenure | Measured to cancellation (churned) or last observed activity month (active) |
| Observation window | Flight activity covers 2017-2018; the calendar table covers 2012-2018 |

Full rationale for every rule: [cleaning_log.md](cleaning_log.md).

---

## Limitations and Next Steps

**Limitations**
- Two years of transactional history; no data on routes, fares, spend per flight, or campaign details.
- CLV is historical and uncorrelated with activity, which limits its use for prioritization.
- Promotion and tenure comparisons are not tenure-adjusted.
- `active_months` has not been audited.
- Points redemption (points redeemed versus accumulated) is not covered in these findings.
- Province-level geography only.

**Next steps**
1. Audit the `active_months` definition and recompute engagement rates (flights per tenure month).
2. Compare promotion and Standard members at matched tenure.
3. Recompute the 2018 growth with promotion members excluded.
4. Add city-level and revenue-share-versus-member-share analysis for Q5.
5. Add a points redemption analysis.
6. Investigate how loyalty tiers are assigned relative to spend.
