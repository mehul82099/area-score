# area-score

One scorecard format for the areas you are comparing to live in: rate each one 1 to 5 on the same six things, weight what you care about, and get a ranked scorecard plus the dimension that actually decides it.

One Python file, no dependencies, no network, no map data, no state, and no clock reads.

## The problem

Razorpay's Fix My Itch list carries this one in **Real Estate**: "Why don't homebuyers have standardized neighborhood quality data reports?", itch score 94.5, the top score in that filter. Checked on the live list on **2026-12-28** (`razorpay.com/m/fix-my-itch`, ALL PROBLEMS, Real Estate filter).

The list is curated by Razorpay from what people submitted. The score is theirs, not a demand survey, and this repo does not claim the problem is big or that anyone asked for this tool.

The complaint is about standards, not about data: two people visit the same six areas and come away comparing noise in one with transport in another. This tool fixes the six things and the scale, so the comparison is like for like, and then it tells you which of the six is doing the deciding, which is usually the part people did not notice.

## What it does

```
python3 area_score.py --area "NAME:noise=4,water=3,power=5,transport=2,safety=4,green=3" [--area ...] [--weight transport=3]
```

The six dimensions, each scored **1 to 5**, all six required for every area:

`noise`, `water`, `power`, `transport`, `safety`, `green`

`--weight DIMENSION=N` makes a dimension count more (default 1 each). Nothing else: no addresses, no maps, no scores fetched, nothing stored.

## Quick start

```
$ python3 area_score.py --area "Whitefield:noise=4,water=3,power=5,transport=2,safety=4,green=4" --area "Indiranagar:noise=2,water=4,power=4,transport=5,safety=4,green=2" --area "Sarjapur Road:noise=3,water=2,power=3,transport=3,safety=3,green=3"
3 areas, weighted score out of 5, best first
  Whitefield         3.67  noise 4 water 3 power 5 transport 2 safety 4 green 4
  Indiranagar        3.50  noise 2 water 4 power 4 transport 5 safety 4 green 2
  Sarjapur Road      2.83  noise 3 water 2 power 3 transport 3 safety 3 green 3
best Whitefield 3.67, worst Sarjapur Road 2.83, 0.83 apart
the widest gap between them is power (5 against 3)
$ python3 area_score.py --area "Whitefield:noise=4,water=3,power=5,transport=2,safety=4,green=4" --area "Indiranagar:noise=2,water=4,power=4,transport=5,safety=4,green=2" --weight transport=3 --weight water=2
2 areas, weighted score out of 5, best first
  Indiranagar        3.89  noise 2 water 4 power 4 transport 5 safety 4 green 2
  Whitefield         3.22  noise 4 water 3 power 5 transport 2 safety 4 green 4
best Indiranagar 3.89, worst Whitefield 3.22, 0.67 apart
the widest gap between them is transport (5 against 2)
```

## What the numbers mean

- **Weighted score** = sum of (score x weight) over the six, divided by the sum of the weights. Always out of 5, so a change of weights does not change the scale.
- Areas are ranked best first; ties break on the name so the order is stable.
- The footer names the best and worst and the gap between them, then the **widest gap** on a single dimension between those two, which is the thing that separates them most.
- One area on its own is allowed: it prints its score and says the gap is 0.00.

## Limits

- **Every score is your own judgement.** There is no data source, no survey and no standard behind the 1 to 5 scale: the standardisation is that you use the same six things every time, not that the numbers mean anything outside your own comparison.
- Six fixed dimensions. If your decision turns on something else (schools, flood risk, commute time), this tool cannot see it.
- Equal weights by default, and a weight is a whole number: it is a preference you set, not a measurement.
- One area needs all six scores, because a missing one would make the averages incomparable. That is a deliberate refusal rather than a bug.
- No state: nothing is written, so there is no history and nothing to lose. A scorecard is as good as the run you typed.
- Python 3.9 or newer. No third-party packages.

## Landscape, checked 2026-12-28

None of these were used, tested or compared; they are what a search for this problem turns up, so that nobody mistakes this repo for the only option.

- **Property portals and locality review pages**, which carry user reviews and locality pages for Indian cities, and are the closest thing to a standard neighbourhood report.
- **Neighbourhood scoring and livability indexes** published by research groups and city datasets, which use their own indicators and their own weights.
- **Spreadsheets**, which is what most people actually use for this.

Those either give you someone else's indicators or nothing at all. This repo gives you your own six, the same way every time, in one command with no account.

## Tests

```
python -m unittest -v
```

15 tests, standard library only. They cover parsing an area, a missing dimension, an unknown one, a duplicate one, a score out of range, a score that is not a number, a blank name, no scores at all, weights and bad weights, the ranking order, the weight change that flips the order, a single area, duplicate area names and no areas at all.

CI runs the same suite on ubuntu-24.04 and windows-latest with Python 3.9 and 3.13.

## License

MIT. Copyright (c) 2026 Mehul Jhabak.
