# Undervisited Radar Forecaster

[![Competition](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/BokeXe/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/BokeXe/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Reads one snapshot of game records from `/input/<id>.in` and writes a ranked
shortlist of up to 10 eligible games (under 25,000 visits) most likely to pass
100,000 visits within 30 days, to `/output/<id>.out`.

The forecaster estimates each game's current daily level and recent growth,
discounts one-day spikes back to their pre-spike baseline, lets growth persist
in proportion to staying power (favorites share and session length), scales
growth by the platform drift measured on established games, and projects 30
days of visits. Games projected past the breakout line are ranked by their
projected total; a weak, drifting-down week with no strong candidate yields an
empty list.
