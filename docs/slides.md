---
marp: true
theme: default
paginate: true
html: true
style: |
  table {
    margin-left: auto;
    margin-right: auto;
  }
---

# Statistics in the Wild

**Brendan Cooley**

*Updated: November 2025*

---

## Background

- Political Science
  - Ph.D. Politics, Princeton 2020
  - International trade, conflict
  - Why do the U.S. and China not get along?
- -> Baseball
  - Big League Advantage (2020-2024)
  - Los Angeles Dodgers (2024-present)

---

## Some Baseball Background

<div style="display: flex; justify-content: space-around; gap: 20px;">
<div style="text-align: center;">

### Not Hit
<iframe src="https://streamable.com/m/brice-turang-strikes-out-swinging-bao3jj?partnerId=web_video-playback-page_video-share" width="560" height="315"></iframe>

</div>
<div style="text-align: center;">

### Hit
<iframe src="https://streamable.com/m/miguel-rojas-homers-1-on-a-fly-ball-to-left-field-aa78y8?partnerId=web_video-playback-page_video-share" width="560" height="315"></iframe>

</div>
</div>

---

## Some Baseball Background

**Batting Average**

$$\frac{\text{num hits}}{\text{num at bats}}$$

---

## Example Dataset

| AtBatId | PlayerName | Hit |
|---------|------------|-----|
| 1 | Fernando Tatis Jr. | 0 |
| 2 | Shohei Ohtani | 1 |
| 3 | Aaron Judge | 0 |

and so on...

---

## Similar Datasets in Political Science

- Voter turnout
- Public opinion
  - e.g. measuring support for immigration
- Diplomatic support for a UN resolution

---

## Projecting Player Batting Averages

* *Helpful to think about coin flips*
* *What is the probability of seeing three heads for a fair coin?*
* $0.5 \times 0.5 \times 0.5 = 0.125$

---

## Inverse Problem

*We observe three heads...what is the probability that the coin is fair?*

* $p \in [0, 1]$ -- unknown probability that the coin will land on heads
* If coin is fair, then the probability of three heads is 12.5%
* What if coin shows heads only 25% of the time? 75%? 90%?

---

## Maximum Likelihood Estimation

* One way to estimate the probability -- *Maximum Likelihood*
* Choose $p$ to maximize the probability of observing the data (three heads)
* **What is the Maximum Likelihood Estimate for $p$, conditional on seeing three heads?**
* $\hat{p}_{MLE} = 1$

---

## MLEs for 2025 Batting Averages

Using Retrosheet play-by-play data from the 2025 season...

---

## The Results (MLE)

| name            |   hits |   at_bats |   ba_mle |
|:----------------|-------:|----------:|---------:|
| Ryne Nelson     |      1 |         1 |    1.000 |
| Brewer Hicklen  |      2 |         3 |    0.667 |
| Trey Lipscomb   |      2 |         4 |    0.500 |
| Rob Brantly     |      3 |         7 |    0.429 |
| Kevin Alcantara |      4 |        11 |    0.364 |
| Tomas Nido      |     12 |        35 |    0.343 |
| Aaron Judge     |    192 |       569 |    0.337 |
| Jonny DeLuca    |     19 |        57 |    0.333 |
| Bryce Johnson   |     26 |        78 |    0.333 |
| Richie Palacios |     14 |        42 |    0.333 |
| Billy Cook      |      2 |         6 |    0.333 |
| Petey Halpin    |      2 |         6 |    0.333 |
| Joey Loperfido  |     32 |        97 |    0.330 |
| Jonathan Aranda |    118 |       371 |    0.318 |
| Manuel Margot   |      6 |        19 |    0.316 |
| Miguel Andujar  |    102 |       325 |    0.314 |
| Bo Bichette     |    189 |       605 |    0.312 |
| Jacob Wilson    |    151 |       488 |    0.309 |
| Carlos Cortes   |     29 |        94 |    0.309 |
| George Springer |    173 |       565 |    0.306 |

---

## Discussion

1. *Why is the MLE for a player's batting average not a good projection for their performance tomorrow?*
2. What are some ways we could improve our projections?

---

## The Importance of a Good Prior

* What is a *prior*?
* What's a good prior for a player's batting average?
* The Beta distribution is a natural choice for modeling probabilities.

---

## "Regularized" Batting Average Projections

$$
\text{BA}_{MAP} = \frac{\text{Hits} + \alpha}{\text{At Bats} + \alpha + \beta}
$$

- $\alpha$ - "pseudo" prior hits (85)
- $\beta$ - "pseudo" prior outs (250)
- $\alpha + \beta$ - "pseudo" prior at bats (335)
- Prior batting average: $85/(85+250) \approx 0.254$

---

## Results (Shrinkage vs MLE)

| name              |   hits |   at_bats |   ba_mle |   ba_map |
|:------------------|-------:|----------:|---------:|---------:|
| Aaron Judge       |    192 |       569 |    0.337 |    0.306 |
| Bo Bichette       |    189 |       605 |    0.312 |    0.291 |
| Jonathan Aranda   |    118 |       371 |    0.318 |    0.288 |
| Vladimir Guerrero |    202 |       664 |    0.304 |    0.287 |
| Jacob Wilson      |    151 |       488 |    0.309 |    0.287 |
| George Springer   |    173 |       565 |    0.306 |    0.287 |
| Nico Hoerner      |    191 |       630 |    0.303 |    0.286 |
| Trea Turner       |    183 |       606 |    0.302 |    0.285 |
| Jeremy Pena       |    150 |       493 |    0.304 |    0.284 |
| Miguel Andujar    |    102 |       325 |    0.314 |    0.283 |
| Yandy Diaz        |    175 |       583 |    0.300 |    0.283 |
| Josh Naylor       |    176 |       590 |    0.298 |    0.282 |
| Bobby Witt        |    185 |       625 |    0.296 |    0.281 |
| Ernie Clement     |    181 |       618 |    0.293 |    0.279 |
| Luis Arraez       |    183 |       631 |    0.290 |    0.277 |
| Jake Mangum       |    120 |       405 |    0.296 |    0.277 |
| Gerardo Perdomo   |    173 |       597 |    0.290 |    0.277 |
| Chandler Simpson  |    122 |       414 |    0.295 |    0.276 |
| Romy Gonzalez     |     97 |       324 |    0.299 |    0.276 |
| Daylen Lile       |     96 |       321 |    0.299 |    0.276 |

---

## How Can We Improve Upon This Projection?

- Player-specific priors (handedness, position, etc.)
- Time-varying talent (aging curves)
- Context (ballpark effects, opponent quality)

---

## That Was Fun!

**What are some similar problems in political science?**

---

## Questions?
