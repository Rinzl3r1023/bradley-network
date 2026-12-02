# Sybil-resistance simulation (first pass)

Tests whether trust-graph reputation, in the style of SybilRank, stops fake reporters from carrying weight in Bradley's corroboration step. This backs section 8.1 of the white paper.

Synthetic graphs only. This is analysis code, not production code.

## Run

```
python3 farms.py      # large fake farms (50 accounts): breach rate by graph shape, size and attack edges
python3 variants.py   # small clusters sized to K: breach rate by graph shape, size, compromised members and extra seeds
python3 ksweep.py     # small world, 100 members: breach rate as the corroboration threshold K rises
```

Pure Python 3, no dependencies. Seeds are fixed, so results reproduce exactly. Each script takes a few minutes.

## Setup

- **Honest graph:** "founder star" (one person vouches for almost everyone, which is what launch looks like) or "small world" (Watts–Strogatz, about 6 ties each, which is what a healthy community looks like). 30 to 1,000 members.
- **Attacker:** 1 to 3 compromised or persuaded real members vouch for fake accounts. Fakes are either a large, dense farm (50 accounts) or a small cluster sized to K.
- **Seeds:** trust starts at the founder, optionally plus 5 organization seeds that each know 3 members.
- **Breach:** at least K fake accounts score at or above the honest 10th percentile, so they carry weight.
- **Proposed pass bar:** breach rate of 1% or less with up to 3 compromised members, at launch size, with a K that honest reporters can reach.

## First-pass results

- **Large farms are caught.** The breach rate was 0% in almost every cell, and 17% at worst (1,000 members, 10 attack edges). See `farms.py`.
- **Small clusters sized to K get through.** With one compromised member, 31–51% of small-world runs were breaches; with three, 73–85%.
- **Raising K helps but doesn't reach the bar.** 100 members, one compromised member: 47% at K=3, falling to 13% at K=12.
- **Extra organization seeds don't fix it consistently,** and on the founder star they make it worse.
- **The founder star holds only at larger sizes.** At 100 members or more it never breached, but at 30 members it breached in 11% and 32% of runs with two and three compromised members. Where it holds, it's because one person approves everyone, so that person's key is the whole defense.

## Not tested

Compromised real members who report directly (SybilRank scores them as honest by design), reputation history and decay, and real vouch data. A rerun on real data would replace these numbers.

## Review

So far this code has been run by one author and re-run independently with identical results, but its logic hasn't been reviewed by a second person. Reviews and extensions are welcome. Open an issue using the "Attack on the design" template.
