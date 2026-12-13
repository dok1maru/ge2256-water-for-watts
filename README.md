# Water for Watts

Code and figures for our GE2256 group project report (Game Theory Applications to Business, City University of Hong Kong, Semester A 2026/27):

**Water for Watts: Why the Syr Darya Water–Energy Exchange Is Hardest to Keep in the Years It Matters Most**

You do not need to run anything to see the results: the figures and the main numbers are on this page. The scripts are here so that every number in the report can be checked.

## The three results in 20 seconds

The curve is the value of future cooperation. Each horizontal line is what one side can gain by cheating today (its temptation). A side keeps the deal once the curve is above its line, so the threshold is the point where they meet.

![Animation: the value of the future against each temptation](output/thresholds.gif)

## The question

Kyrgyzstan (upstream) can keep water in the Toktogul reservoir in winter and release it in summer, when Kazakhstan and Uzbekistan (downstream) need it for irrigation. In exchange, the downstream countries deliver electricity or fuel in winter. No court can enforce this exchange, so each side is tempted to break it. We model it as a repeated Prisoner's Dilemma and ask when the exchange can be kept.

![Figure A1: the exchange in one year](output/figure_a1.png)

## The game

Upstream **U** chooses *Store* or *Release*. Downstream **D** chooses *Pay* or *Not pay*. Storing costs U the amount c and gives D the benefit b. The payment is e.

| | D: *Pay* | D: *Not pay* |
|---|:---:|:---:|
| **U: *Store*** | e − c, b − e | −c, b |
| **U: *Release*** | e, −e | **0, 0** |

*Release* and *Not pay* are dominant, so the one-shot game has one Nash equilibrium, (*Release*, *Not pay*). Moving one after the other does not change this. The thick branches show the subgame-perfect equilibrium:

![Figure A2: game trees of the one-shot game](output/figure_a2.png)

## The repeated game

With grim trigger strategies a player cooperates if what it gains by cheating today is not larger than the value of future cooperation:

$$\text{temptation} \le \frac{\delta}{1-\delta} v \quad\Longleftrightarrow\quad \delta \ge \frac{\text{temptation}}{\text{temptation}+v}$$

Here δ is the discount factor and v is the expected payoff per year. A year is normal or low-water. In a low-water year the temptation is much larger, but v is an average over both kinds of years. This is why the exchange is hardest to keep in dry years.

## Results

All money values are in US$ million per year. The probability of a low-water year is 0.25.

| | Normal year | Low-water year |
|---|:---:|:---:|
| Cost to U of storing, c | 9.8 | 47.7 |
| Benefit to D, b | 23.4 | 66.6 |
| Payment, e = (b + c) / 2 | 16.6 | 57.15 |
| Upstream threshold for δ | 0.57 | 0.86 |
| Downstream threshold for δ | 0.69 | 0.88 |

- **Result 1.** Full cooperation needs δ ≥ 0.88. The low-water year decides.
- **Result 2.** Cooperation in normal years only needs δ ≥ 0.76. With medium patience the exchange works in normal years and fails in dry years.
- **Result 3.** If downstream pays in six instalments, its threshold falls to 0.56, but upstream can still keep the stored water, so its threshold stays at 0.86.

![Figure A3: critical discount factors](output/figure_a3.png)

The full list of numbers is in [`output/numbers.txt`](output/numbers.txt).

## Files

| File | What it does |
|---|---|
| [`model.py`](model.py) | Turns the payoff data into c, b and e and computes the thresholds. Prints every number in Tables A1 and A2 and the other numbers quoted in the text. |
| [`figure_a3.py`](figure_a3.py) | Draws Figure A3. |
| [`animation.py`](animation.py) | Makes the animation above (`output/thresholds.gif` and `output/thresholds.mp4`). |
| [`figures_a1_a2.tex`](figures_a1_a2.tex) | LaTeX source of Figures A1 and A2. |
| [`output/`](output) | The results: the three figures, the animation and `numbers.txt`. |

## How to run

Python 3.8 or newer with `numpy` and `matplotlib`:

```
pip install -r requirements.txt
python model.py
python figure_a3.py
python animation.py      # also needs ffmpeg
```

Figures A1 and A2 are drawn with LaTeX (packages `istgame` and `txfonts`):

```
pdflatex figures_a1_a2.tex
```

## Data

Payoffs come from Abbink, K., Moller, L. C., & O'Hara, S. (2005), *The Syr Darya River conflict: An experimental case study* (working paper), Appendix B, treatment without Uzbek reservoirs. One taler is US$100,000 per year. The probability of a low-water year is our assumption.
