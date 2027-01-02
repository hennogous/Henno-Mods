# Quarter construction cost

Henno replaced the city-wide construction penalties with native research
progression for Bakers, Tailors and Apothecaries. Use 60 Production,
COST_PROGRESSION_GAME_PROGRESS and parameter 250. Keep RequiresPopulation
and OnePerCity enabled. The number of Quarters has no effect on price.

On Standard speed the higher completion percentage of the Technology and
Civics Trees gives 60, 105 and 150 Production at 0%, 50% and 100%.
Gold and Faith prices follow native conversion, discounts and rounding.
The December city penalty rules and their tooltip override are retired.

The district descriptions and website use LOC_CSC_QUARTER_COST_PROGRESS.
The district pages reuse the Quarters overview's construction chapter via
project/localization/CSC_QUARTERS_PEDIA.md. The player rules live in
design/supply-chain-framework.md. Run test_quarter_construction.py for
offline checks. No live match was used for this change.
