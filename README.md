# ECO346 Assignment 2 – FA24-BED-002

**Course:** Data Visualization Techniques for Economists (Section B)
**Language:** Python
**Focus country:** Korea, Rep. (KOR)
**Comparison countries:** Congo, Rep. (COG), Indonesia (IDN), Netherlands (NLD), Iran (IRN), Pakistan (PAK)
**Code:** [code/ECO346_A2_FA24_BED_002.py](code/ECO346_A2_FA24_BED_002.py)

## Question 1: Ranking the world three ways
![Figure 1](figures/figure1_slopegraph.svg)

Korea's world ranks: I1 = 2, I2 = 2, I3 = 4

Korea ranks near the top under every index: 2nd with both I1 and I2, and 4th once women’s labour force participation is added. Changing the aggregation rule matters little. Between I1 and I2, the six countries move by only 1.5 places on average, and the largest shift is Iran’s, from 66th to 61st.

Adding a sixth indicator matters much more, with an average change from I1 to I3 of 7.67 places. Iran falls from 66th to 84th and Pakistan from 116th to 128th, reflecting their low participation scores (0.14 and 0.24). The Netherlands, Indonesia and Congo move up. A country’s rank therefore depends more on which dimensions the index includes than on whether they are averaged arithmetically or geometrically.


## Question 2: How the indicators move together
![Figure 2a](figures/figure2a_heatmap.svg)
![Figure 2b](figures/figure2b_profiles.svg)

**Least correlated indicator:** [ ]

Least correlated indicator: Women's labour force participation (lfp_female)

Women’s labour force participation is by far the least correlated indicator. Its mean absolute correlation with the other seven is only 0.044, compared with 0.555 to 0.700 for the rest. Its strongest link, with log GDP per capita, is just 0.13. Higher income, health and education therefore do not by themselves indicate that more women work.

The country profiles show the same pattern. Korea scores at least 0.95 on income, health, tertiary enrolment and internet use, but only 0.57 on women’s participation. Congo scores highest of the six on participation (0.66) despite very low tertiary enrolment (0.10). Iran performs reasonably well on most measures but scores only 0.14 on participation. A composite index without this indicator misses a distinct part of development.

## Question 3: One country, four views
![Figure 3](figures/figure3_four_views.svg)

**Base year:** 1997
**Average annual growth, 1950–2022:** [ ] %

Base year: 1997
Average annual growth, 1950–2022: 5.17 %

Korea’s GDP per capita rose from 998 to 41,321 international dollars between 1950 and 2022, about 41 times, with average annual log growth of 5.17%. The four views highlight different features of this change. The linear axis emphasises the large absolute gains in later decades and compresses the early years. The log axis shows proportional growth, so the speed of different periods can be compared by their slopes.

Indexing to 1997 makes the pre-crisis level a clear benchmark, showing the fall during the Asian financial crisis and the later recovery. The final panel separates trend from short-run movements. In 2020, log GDP per capita fell to 10.561, below both the moving average (10.583) and the HP trend (10.584). By 2022 it stood slightly above the HP trend. Recent growth, about 2% a year from 2018 to 2022, was well below the long-run average. The moving average cannot be calculated for 2021 and 2022.

## Question 4: Trajectories and convergence
![Figure 4a](figures/figure4a_trajectories.svg)
![Figure 4b](figures/figure4b_event_time.svg)
![Figure 4c](figures/figure4c_sigma.svg)

**Korea's doubling year:** [ ]
**SD of log GDP per capita (six countries):** 1950 = [ ], 2022 = [ ]

Korea's doubling year: 1966
SD of log GDP per capita (six countries): 1950 = 0.86, 2022 = 1.02

Korea was the first of the six countries to double its 1950 GDP per capita, in 1966. Iran followed in 1968, the Netherlands in 1971, Indonesia in 1977, Congo in 1981 and Pakistan in 1983. Event time aligns these different dates, allowing each country’s path before and after doubling to be compared. The doubling year alone does not show whether growth continued afterwards.

The results do not support sigma convergence over the period as a whole. For the six countries, the standard deviation of log GDP per capita rose from 0.86 in 1950 to 1.02 in 2022. For all 141 countries, it rose more sharply, from 0.94 to 1.27. Incomes were therefore more unequal across countries, in proportional terms, at the end of the period than at the start. These endpoint values do not rule out shorter periods of convergence, which should be read from the year-by-year line in Figure 4c.
