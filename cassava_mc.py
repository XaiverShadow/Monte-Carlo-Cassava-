"""
Lab 2 (Solo Build): Monte Carlo risk on a one-hectare cassava venture.
BU-CSC 411 - Modelling and Simulation

All money is in thousands of naira.

Inputs (from the brief)
    yield per hectare : triangular(min 8, most likely 12, max 16) tonnes
    price per tonne   : triangular(min 60, most likely 80, max 110)
    fixed cost        : 500 per season
    variable cost     : 20 per tonne

Run it with:   python cassava_mc.py
"""

import math
import random

# ----------------------------------------------------------------------------
# Settings. The rounding digits below are what I used; if the description of a
# function under "Project Tasks" asks for something different, change it here.
# ----------------------------------------------------------------------------
YIELD_PARAMS = (8, 12, 16)      # (min, most likely, max) tonnes
PRICE_PARAMS = (60, 80, 110)    # (min, most likely, max) per tonne
FIXED_COST = 500
VARIABLE_COST = 20              # per tonne

PROFIT_DIGITS = 2
PROB_DIGITS = 4
SE_DIGITS = 4
CI_DIGITS = 4
Z_95 = 1.96

SEED = 411                      # my own fixed seed
N_TRIALS = 10_000


# ----------------------------------------------------------------------------
# The six functions
# ----------------------------------------------------------------------------
def triangular_from_u(u, low, mode, high):
    """Turn one uniform number u in [0, 1) into a triangular(low, mode, high) value.

    This is inverse transform sampling: I solve F(x) = u for x.
    F is a parabola up to the mode and another parabola after it, so
    I check which side of the mode u falls on.
    """
    if not (low < high and low <= mode <= high):
        raise ValueError("need low < high and low <= mode <= high")

    cut = (mode - low) / (high - low)        # F(mode): share of area left of the mode
    if u < cut:
        return low + math.sqrt(u * (high - low) * (mode - low))
    return high - math.sqrt((1 - u) * (high - low) * (high - mode))


def profit(crop_yield, price, fixed_cost=FIXED_COST, variable_cost=VARIABLE_COST):
    """Profit for one season = revenue - fixed cost - variable cost."""
    revenue = crop_yield * price
    total_cost = fixed_cost + variable_cost * crop_yield
    return round(revenue - total_cost, PROFIT_DIGITS)


def probability_of_loss(profits):
    """Share of trials where profit is below zero (a loss)."""
    if len(profits) == 0:
        raise ValueError("no profits to look at")
    losses = sum(1 for p in profits if p < 0)
    return round(losses / len(profits), PROB_DIGITS)


def _simulate_profits(n_trials, seed, price_mode=PRICE_PARAMS[1],
                      yield_mode=YIELD_PARAMS[1]):
    """Run the season n_trials times and return every profit (used for the histogram).

    The order of the random draws matters, so everyone's numbers match:
    new Random(seed), then in each trial yield first, price second.
    """
    rng = random.Random(seed)
    y_low, _, y_high = YIELD_PARAMS
    p_low, _, p_high = PRICE_PARAMS

    profits = []
    for _ in range(n_trials):
        crop_yield = triangular_from_u(rng.random(), y_low, yield_mode, y_high)
        price = triangular_from_u(rng.random(), p_low, price_mode, p_high)
        profits.append(profit(crop_yield, price))
    return profits


def simulate_loss_probability(n_trials, seed, price_mode=PRICE_PARAMS[1],
                              yield_mode=YIELD_PARAMS[1]):
    """Estimate the probability of a loss with n_trials simulated seasons."""
    profits = _simulate_profits(n_trials, seed, price_mode, yield_mode)
    return probability_of_loss(profits)


def standard_error(p, n):
    """Standard error of a proportion: sqrt(p * (1 - p) / n)."""
    return round(math.sqrt(p * (1 - p) / n), SE_DIGITS)


def confidence_interval(p, n):
    """95 percent confidence interval for a proportion: p plus or minus 1.96 SE."""
    se = math.sqrt(p * (1 - p) / n)          # unrounded here so rounding doesn't pile up
    low = round(p - Z_95 * se, CI_DIGITS)
    high = round(p + Z_95 * se, CI_DIGITS)
    return (low, high)


# ----------------------------------------------------------------------------
# Running the experiments
# ----------------------------------------------------------------------------
def main():
    import csv
    import os
    import statistics

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(out, exist_ok=True)
    lines = []

    def say(text=""):
        print(text)
        lines.append(text)

    # --- 1. The "average" answer from the brief -----------------------------
    mean_yield = sum(YIELD_PARAMS) / 3
    mean_price = sum(PRICE_PARAMS) / 3
    say("1. Profit using averages")
    say(f"   mean yield = {mean_yield:.2f} t, mean price = {mean_price:.2f}")
    say(f"   profit at the means      = {profit(mean_yield, mean_price)}")
    say(f"   profit at the most likely = {profit(12, 80)}")
    say()

    # --- 2. Main run: 10,000 trials -----------------------------------------
    profits = _simulate_profits(N_TRIALS, SEED)
    p = probability_of_loss(profits)
    se = standard_error(p, N_TRIALS)
    low, high = confidence_interval(p, N_TRIALS)

    say(f"2. Main run: {N_TRIALS:,} trials, seed {SEED}")
    say(f"   probability of loss = {p}")
    say(f"   standard error      = {se}")
    say(f"   95% CI              = ({low}, {high})")
    say(f"   mean profit         = {statistics.mean(profits):.1f}")
    say(f"   median profit       = {statistics.median(profits):.1f}")
    say(f"   worst / best        = {min(profits):.1f} / {max(profits):.1f}")
    srt = sorted(profits)
    say(f"   5th percentile      = {srt[int(0.05 * N_TRIALS)]:.1f}")
    say()

    # --- histogram -----------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 4.5))
    counts, edges, patches = ax.hist(profits, bins=50, edgecolor="white")
    for patch, left in zip(patches, edges[:-1]):
        patch.set_facecolor("#c0392b" if left < 0 else "#2e7d32")
    ax.axvline(0, color="black", linewidth=1.2)
    ax.set_xlabel("Profit for one season (thousand naira)")
    ax.set_ylabel("Number of trials")
    ax.set_title(f"Cassava, 1 hectare: profit over {N_TRIALS:,} simulated seasons\n"
                 f"red = loss, probability of loss = {p:.4f}")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "histogram_profit.png"), dpi=150)
    plt.close(fig)

    # --- 3. Sensitivity sweep on the most likely price -----------------------
    say("3. Sweep: most likely price (seed reset to the same value each time)")
    say("   price_mode   P(loss)    SE")
    sweep = []
    for mode in range(60, 115, 5):
        pl = simulate_loss_probability(N_TRIALS, SEED, price_mode=mode)
        sweep.append((mode, pl, standard_error(pl, N_TRIALS)))
        say(f"   {mode:>9}   {pl:.4f}   {sweep[-1][2]:.4f}")
    say()

    with open(os.path.join(out, "sweep_price.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["price_mode", "probability_of_loss", "standard_error"])
        w.writerows(sweep)

    fig, ax = plt.subplots(figsize=(7, 4.2))
    xs = [s[0] for s in sweep]
    ys = [s[1] for s in sweep]
    ax.plot(xs, ys, marker="o")
    ax.axvline(80, color="grey", linestyle="--", linewidth=1)
    ax.set_xlabel("Most likely price per tonne")
    ax.set_ylabel("Probability of loss")
    ax.set_title("How the probability of loss moves with the most likely price")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "sweep_price.png"), dpi=150)
    plt.close(fig)

    # --- which input matters most? (extra check, same size of nudge) --------
    base = simulate_loss_probability(N_TRIALS, SEED)
    price_up = simulate_loss_probability(N_TRIALS, SEED, price_mode=88)   # +10 percent
    yield_up = simulate_loss_probability(N_TRIALS, SEED, yield_mode=13.2)  # +10 percent
    price_dn = simulate_loss_probability(N_TRIALS, SEED, price_mode=72)   # -10 percent
    yield_dn = simulate_loss_probability(N_TRIALS, SEED, yield_mode=10.8)  # -10 percent
    say("4. Which input matters most? Move each most-likely value by 10 percent")
    say(f"   base                      {base:.4f}")
    say(f"   price 80 -> 88  (+10%)    {price_up:.4f}   change {price_up - base:+.4f}")
    say(f"   price 80 -> 72  (-10%)    {price_dn:.4f}   change {price_dn - base:+.4f}")
    say(f"   yield 12 -> 13.2 (+10%)   {yield_up:.4f}   change {yield_up - base:+.4f}")
    say(f"   yield 12 -> 10.8 (-10%)   {yield_dn:.4f}   change {yield_dn - base:+.4f}")
    say()

    # --- 5. What 100 trials would do (for the defence question) -------------
    say("5. Only 100 trials, 8 different seeds")
    small = [simulate_loss_probability(100, s) for s in range(1, 9)]
    say("   estimates: " + ", ".join(f"{x:.2f}" for x in small))
    se100 = standard_error(p, 100)
    lo100, hi100 = confidence_interval(p, 100)
    say(f"   SE with n=100 would be about {se100}, CI about ({lo100}, {hi100})")
    say()

    # --- 6. Big run as a sanity check ---------------------------------------
    big = simulate_loss_probability(1_000_000, 7)
    say(f"6. Sanity check with 1,000,000 trials (seed 7): P(loss) = {big}")

    with open(os.path.join(out, "results.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
