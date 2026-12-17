 One hectare of cassava: how likely is a loss?

Identification:  Name: Edeawe Benedict Student ID: 23/1581 Course: CS GROUP A Code:A067
Lab: 2

 Why these distributions
I only know a lowest, a most likely and a highest value for yield (8 / 12 / 16 t) and for price (60 / 80 / 110 per tonne), and I have no data series. A triangular distribution uses exactly those three numbers. It never goes past the stated limits, and it puts most of the weight near the most likely value. The price triangle is right-skewed (it can rise 30 above the mode but only fall 20 below), so the average price is 83.3, not 80. I would switch to another distribution if I had real data: for example, an empirical or lognormal distribution fitted to past harvest prices, or a distribution with a fatter left tail if drought years are more common than the triangle allows.

-Result (10,000 trials, seed 2026)
- Profit at the average-case figures (12 t at 80): **220**. The simulated mean is **258**, but outcomes range from **-161** to **+856**.
- Probability of loss: p = 0.0375 (3.75%)
- Standard error: sqrt(p(1-p)/n) = 0.0019. The second decimal place (≈0.04) is reliable; the third is not quite settled.
- 95% CI:** 0.0375 ± 1.96 × 0.0019 = [0.034, 0.041]. Under this model, the true chance of a loss is very likely between about 3.4% and 4.1%.

![histogram](https://app.devin.ai/attachments/cc4ad947-6bb9-41aa-b7dc-59a351b9da47/histogram.png#w=960&h=540)

Sensitivity: most likely price (seed reset for each run)
| Most likely price | 65 | 70 | 75 | 80 | 85 | 90 | 95 | 100 | 105 |
|---|---|---|---|---|---|---|---|---|---|
| P(loss) | 0.095 | 0.067 | 0.049 | 0.038 | 0.029 | 0.024 | 0.021 | 0.019 | 0.016 |

Dropping the most likely price from 80 to 70 almost doubles the risk: P(loss) rises by **2.9 percentage points** (3.8% → 6.7%). Raising it to 90 lowers P(loss) by only 1.3 points, so the effect is lopsided: a falling price hurts more than a rising price helps. For comparison, moving the most likely yield by 1 t (12 → 11) adds 1.2 points. Price and yield matter about equally per percent of change. Price is the input most likely to move a long way, because harvest gluts push it down.

The seed is reset for every price so that each run uses the same 20,000 random numbers. Any difference between runs is then caused by the price change alone, not by sampling luck.

 What I would tell my relative
Go ahead, but only with money you can afford to tie up for a season. Under these assumptions, about 1 season in 27 loses money, and the worst simulated loss is about ₦161k. Most seasons make ₦100k–₦400k. The biggest danger is selling at harvest when everyone else does. If you can store the crop, process it into garri, or agree a price in advance, that protects you more than anything else. Treat 3.8% as a lower bound, because the model leaves out several risks (listed in the defence notes).
