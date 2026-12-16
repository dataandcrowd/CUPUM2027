# Auckland city-centre cordon charge: mode shift and who shifts

Cordon-Lite agent-based model. Results note for questions 2 and 5a. Prepared 30 November 2026.

## Summary

- **Car to public transport (Q2).** At a NZ$6 morning peak charge, about **4,160 of the 19,000 cars** that drive in each morning move to public transport, about 1 in 5 (22%). At NZ$18 the figure rises to about **9,050 cars a day**, nearly half (48%).
- **An LLM-based decider gives a larger response.** When a large language model makes the choices instead of the calibrated rule, the shift is larger: about 5,780 cars a day at NZ$6 and 12,330 at NZ$18. Read the rule figures as the central estimate and the LLM figures as an upper sensitivity.
- **Who shifts (Q5a).** The shift is strongly graded by value of time, the model's proxy for income. At NZ$6, 34% of drivers in the lowest value-of-time fifth switch to public transport, against 12% in the highest fifth. Higher value-of-time commuters mostly keep driving and pay the charge.
- **Not covered.** Ethnicity cannot be analysed (the agents carry no ethnicity), and the value-of-time groups are synthetic, not tied to real household incomes or home areas.

## 1. What the model is

Cordon-Lite simulates 950 commuters who drive into the Auckland city centre (SA3 "Auckland City Centre") in the morning peak. They are a 5% sample (a proxy) of the commuters behind the 19,000 cars that cross the cordon in the charged morning hours. Before the charge about 85% of them drive (about 810 agents in each run), and we scale these drivers to the observed **19,000 cars**, so **one driving agent stands for about 23.4 cars**. Shares do not depend on this scaling. Home locations follow the 2023 Census journey-to-work flows by SA2. Commuters drive congested roads (calibrated to NZTA counts and the TomTom index, with motorway flow breakdown) and queue at the cordon gates.

Every morning each commuter chooses one of three options: **drive** (and at what time), **take public transport**, or **work from home**. Walking and cycling are not options in the model.

The run covers 10 weekdays. Days 1 to 5 have no charge. A time-of-use charge starts on day 6. We compare days 2 to 5 (before) with days 6 to 10 (with the charge). Each scenario runs with three random seeds and the figures below are the mean.

Two kinds of decider are compared.

| Decider | How it chooses | Status |
|---|---|---|
| Rule | Random-utility choice over a generalised cost (time, money, parking, lateness, habit) | Calibrated: base car share about 0.85, a car response of -15% to -30% at NZ$6 |
| LLM | A large language model (Claude Sonnet) reads the commuter's situation and recent days and chooses, giving a reason | Not calibrated to the response; used as a sensitivity |

## 2. Car to public transport (Q2)

### Mode shares, mean of three seeds

| Charge | Decider | Car before | Car with charge | PT before | PT with charge | WFH with charge |
|---|---|---|---|---|---|---|
| NZ$6 | Rule | 85.3% | 64.4% | 14.7% | 33.4% | 2.2% |
| NZ$6 | LLM | 83.9% | 54.8% | 16.1% | 42.0% | 3.2% |
| NZ$18 | Rule | 85.3% | 31.8% | 14.7% | 55.3% | 12.9% |
| NZ$18 | LLM | 83.9% | 25.4% | 16.1% | 70.7% | 4.0% |

### How many people shift

A commuter counts as shifting when their usual mode (the mode they used on most days) was car before the charge and public transport with it. Counts are scaled so that the drivers before the charge equal the observed 19,000 cars (about 23.4 cars per agent).

| Charge | Decider | Car to PT, cars a day | Range over seeds | Share of drivers | Car to WFH, cars a day |
|---|---|---|---|---|---|
| NZ$6 | Rule | **4,160** | 4,020 to 4,230 | 22% | 490 |
| NZ$6 | LLM | 5,780 | 5,590 to 5,890 | 30% | 810 |
| NZ$18 | Rule | **9,050** | 8,910 to 9,190 | 48% | 2,870 |
| NZ$18 | LLM | 12,330 | 12,050 to 12,480 | 65% | 950 |

No commuter moved the other way (public transport to car).

The daily count of public transport trips rises by almost the same amount (NZ$6: +4,170 rule, +5,900 LLM), which confirms that the shift is persistent over the charged days and not a one-day reaction.

## 3. Who shifts, by value of time (Q5a)

The model has no income variable. Each commuter has a **value of time** (NZ$ per hour, drawn from a lognormal distribution as in the Auckland pricing model the study builds on). Value of time rises with income in transport appraisal, so we use its fifths (quintiles) as a socio-economic proxy. Q1 is the lowest value of time, Q5 the highest.

### Share of drivers who switch to public transport

| Value-of-time fifth | Median VoT (NZ$/h) | NZ$6 Rule | NZ$6 LLM | NZ$18 Rule | NZ$18 LLM |
|---|---|---|---|---|---|
| Q1 (lowest) | 4.6 | **34%** | 43% | 64% | 71% |
| Q2 | 7.1 | 23% | 36% | 51% | 67% |
| Q3 | 9.9 | 22% | 32% | 50% | 70% |
| Q4 | 13.7 | 20% | 26% | 45% | 68% |
| Q5 (highest) | 21.1 | **12%** | 17% | 30% | 50% |

Shares pool the three seeds. The 95% intervals are about plus or minus 4 percentage points (see `q5a_summary.csv`).

![Share of drivers switching to PT by value-of-time fifth](fig_q5a_quintile.png)

### Cars a day, NZ$6 charge, rule decider

| Value-of-time fifth | Cars driving in before the charge | Cars a day moving to PT | Share |
|---|---|---|---|
| Q1 (lowest) | 3,660 | 1,230 | 34% |
| Q2 | 3,790 | 880 | 23% |
| Q3 | 3,710 | 800 | 22% |
| Q4 | 3,810 | 770 | 20% |
| Q5 (highest) | 4,020 | 480 | 12% |
| Total | 19,000 | 4,160 | 22% |

Band figures are rounded to the nearest 10, so they may not add exactly to the total.


### What this means

- **Lower value-of-time commuters change their behaviour; higher value-of-time commuters pay.** At NZ$6 the lowest fifth is almost three times as likely to leave the car as the highest fifth, under both deciders.
- **At NZ$18 the highest fifth turns to working from home rather than public transport** under the rule (26% of Q5 drivers work from home, against 5% of Q1).
- **Some drivers cannot switch.** Between 12% (Q5) and 17% (Q1) of commuters have no realistic alternative to the car (trades and work-vehicle users). Leaving them out, the NZ$6 rule shift is 42% in Q1 and 14% in Q5.
- **Equity reading.** A charge reduces traffic mainly by moving lower value-of-time commuters to public transport. Whether this is a burden (a longer or less convenient trip) or a benefit (lower costs) depends on public transport quality on their corridor. The model reports the trade, not the welfare outcome.

## 4. Caveats

1. **The population is car commuters into the city centre in the AM peak.** People who already walk, cycle or take PT are mostly outside it, as are trips that do not cross the cordon.
2. **Value of time is a proxy, not income.** It is drawn independently of home location, so the quintiles are not linked to real household incomes, deprivation (NZDep) or areas. The LLM is told the commuter's costs and time, not an income, and is instructed not to reason from stereotypes.
3. **Ten days is a short-run response.** Longer-run changes (moving house or job, buying a car or not) are not modelled.
4. **Fixed routes.** Drivers keep their route, so the model cannot say whether traffic diverts from motorways to local streets (Q3).
5. **The rule decider is calibrated, the LLM is not.** The LLM's larger response is a sensitivity, not a forecast.
6. **No emissions module** (Q4) and **no ethnicity attribute** (Q5b). Both could be approximated in post-processing (emission factors on vehicle-km; Census ethnicity by home SA2 at the area level), but neither is done here.

## Source files

- Script: `scripts/stakeholder_shift_report.py`
- Tables: `docs/stakeholder/q2_summary.csv`, `q2_transitions_by_seed.csv`, `q2_daily_by_seed.csv`, `q5a_summary.csv`, `q5a_quintile_by_seed.csv`
- Runs: `runs/full_R-clock_s{1,2,3}`, `runs/full_H-clock_s{1,2,3}` and their `_peak18` versions
