"""Compute the results of experiment 11 from the raw numbers of one model.

`task mismatch:report` prints them for both models. Every interval resamples whole scenes,
because the three messages of a scene share a fact.
"""

import argparse
import math
from collections.abc import Callable
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from mismatch.coding import Exchange, one_way, with_check, wrong
from mismatch.items import Receiver
from mismatch.records import MessageRecord, Reading, RunRecord

type Array = NDArray[np.float64]
type Statistic = Callable[[NDArray[np.intp]], float]

RESAMPLES = 10_000
TARGET = 0.01
MARGIN = 7
STEP = 8
CHECK = 8
MISMATCHED = (Receiver.REWORDED, Receiver.LACKS, Receiver.STALE, Receiver.OTHER)
# The receivers that the sender cannot tell apart in the comparison of repairs.
UNKNOWN = (Receiver.LACKS, Receiver.STALE)
IMAGINED = (Receiver.SAME, Receiver.LACKS, Receiver.STALE, Receiver.OTHER)


def interval(statistic: Statistic, scenes: int) -> str:
    """The statistic on all scenes, with a 95% bootstrap interval over scenes."""
    rng = np.random.default_rng(0)
    draws = [statistic(rng.integers(0, scenes, scenes)) for _ in range(RESAMPLES)]
    low, high = np.nanpercentile(draws, [2.5, 97.5])
    return f"{statistic(np.arange(scenes)):.3f} [{low:.3f}, {high:.3f}]"


def mean_of(values: Array) -> Statistic:
    """The mean over the picked scenes; `values` has one row for each scene."""
    return lambda picked: float(np.nanmean(values[picked]))


def curve(wrong_surprise: Array, right_surprise: Array) -> Statistic:
    """The chance that a wrong reading is more surprising than a right one, ties as half."""

    def area(picked: NDArray[np.intp]) -> float:
        a, b = wrong_surprise[picked].ravel(), right_surprise[picked].ravel()
        a = a[~np.isnan(a)]
        return float(np.mean((a[:, None] > b).astype(float) + 0.5 * (a[:, None] == b)))

    return area


def slope(x: Array, y: Array) -> Statistic:
    return lambda picked: float(np.polyfit(x[picked].ravel(), y[picked].ravel(), 1)[0])


def needed_bits(rival_count: float) -> int:
    """The fewest bits that keep the chance of an error at the target."""
    bits = 0
    while wrong(rival_count, bits) > TARGET:
        bits += 1
    return bits


class Table:
    """The run as arrays: one row for each scene, one column for each message."""

    def __init__(self, run: RunRecord) -> None:
        self.run = run
        self.scenes = len(run.scenes)

    def messages(self, value: Callable[[MessageRecord], float]) -> Array:
        return np.array([[value(s.message) for s in r.sent] for r in self.run.scenes])

    def surprise(self, receiver: Receiver) -> Array:
        return self.messages(lambda m: -m.views[receiver].log2_probability)

    def rivals(self, receiver: Receiver) -> Array:
        return self.messages(lambda m: m.views[receiver].rivals)

    def fact_surprise(self, receiver: Receiver) -> Array:
        return np.array([-r.fact.views[receiver].log2_probability for r in self.run.scenes])

    def fact_rivals(self, receiver: Receiver) -> Array:
        return np.array([r.fact.views[receiver].rivals for r in self.run.scenes])

    def readings(self, receiver: Receiver, value: Callable[[Reading], float]) -> Array:
        return np.array([[value(s.readings[receiver]) for s in r.sent] for r in self.run.scenes])


def cost_section(t: Table) -> None:
    same, lacks = t.surprise(Receiver.SAME), t.surprise(Receiver.LACKS)
    print("\n## Cost, in bits for each message")
    for r in Receiver:
        print(f"{r:9} {interval(mean_of(t.surprise(r)), t.scenes)}")
    neutral = t.messages(lambda m: -m.log2_neutral)
    print(f"no context {interval(mean_of(neutral), t.scenes)}")
    print(f"characters {t.messages(lambda m: len(m.text)).mean():.1f}")
    print(
        "P1 saving from the fact",
        interval(lambda k: float(1 - same[k].sum() / lacks[k].sum()), t.scenes),
        f"; cheaper for {np.mean(same < lacks):.0%} of messages",
    )
    stale = t.surprise(Receiver.STALE)
    share = mean_of((stale > lacks).astype(float))
    print("P6 stale costs more than lacks, share", interval(share, t.scenes))
    print("   mean difference, bits", interval(mean_of(stale - lacks), t.scenes))
    mixture = -np.log2(np.mean([2.0 ** -t.surprise(r) for r in IMAGINED], axis=0))
    for r in IMAGINED:
        print(f"mixture minus the code for {r}: {np.mean(mixture - t.surprise(r)):+.2f}")
    code = np.array([[s.code_bits for s in r.sent] for r in t.run.scenes])
    print(f"arithmetic code, real length {code.mean():.1f}")


def reading_section(t: Table) -> None:
    print("\n## Arithmetic code, read with another context")
    right = t.messages(lambda m: -m.views[Receiver.SAME].log2_probability / m.tokens)
    fluent_limit = float(np.percentile(t.messages(lambda m: -m.log2_neutral / m.tokens), 95))
    plausible_limit = float(np.percentile(right, 95))
    print(
        f"limits, bits for each token: fluent {fluent_limit:.2f}, plausible {plausible_limit:.2f}"
    )
    pooled: dict[str, list[Array]] = {"P3 fluent": [], "P12 fluent and plausible": []}
    wrong_all = []
    for r in (Receiver.SAME, *MISMATCHED):
        exact = t.readings(r, lambda x: float(x.exact))
        print(f"P2 {r:9} exact {interval(mean_of(exact), t.scenes)}")
        if r is Receiver.SAME:
            continue
        failed = np.where(exact == 1, np.nan, 1.0)
        seen = failed * t.readings(r, lambda x: -x.log2_receiver / x.tokens)
        whole = failed * t.readings(r, lambda x: float(x.complete and len(x.text.split()) > 1))
        fluent = t.readings(r, lambda x: -x.log2_neutral / x.tokens) <= fluent_limit
        ended = failed * t.readings(r, lambda x: float(x.complete))
        pooled["P3 fluent"].append(ended * fluent)
        pooled["P12 fluent and plausible"].append(whole * fluent * (seen <= plausible_limit))
        wrong_all.append(seen)
        total = failed * t.readings(r, lambda x: -x.log2_receiver)
        likelier = np.where(np.isnan(total), np.nan, (total <= t.surprise(r)).astype(float))
        passes = failed * t.readings(r, lambda x: float(x.same_code))
        for name, values in pooled.items():
            print(f"{name}, of the wrong ones {interval(mean_of(values[-1]), t.scenes)}")
        print(f"P4   area under the curve {interval(curve(seen, right), t.scenes)}")
        print(f"     as probable to them as the truth {interval(mean_of(likelier), t.scenes)}")
        print(f"     passes the length check {interval(mean_of(passes), t.scenes)}")
    for name, values in pooled.items():
        print(f"{name}, all receivers", interval(mean_of(np.concatenate(values, 1)), t.scenes))
    print("P4 all receivers", interval(curve(np.concatenate(wrong_all, 1), right), t.scenes))


def most_rivals(t: Table, receiver: Receiver) -> Array:
    """At most 1/q messages can have a probability of q or more."""
    return 2.0 ** t.surprise(receiver)


def redundancy_section(t: Table) -> None:
    print("\n## How much redundancy a message needs to survive")
    own = np.ceil(t.surprise(Receiver.SAME))
    letters = t.messages(lambda m: len(m.text))
    dense = t.messages(lambda m: len(m.text.replace(" ", "")))
    print(f"plain text {8 * letters.mean():.0f} bits: the words always arrive")
    receivers = (Receiver.SAME, *MISMATCHED)
    print("robust code, share that arrives, for", ", ".join(receivers))
    for spare in (0, 3, 7, 10, 15, 20, 30, 40):
        arrives = [1 - sent_as(t, own + spare, (r,))[1] for r in receivers]
        print(f"  {spare:2} spare bits: " + " ".join(f"{a.mean():6.1%}" for a in arrives))
    print("the same, if every receiver had the most rivals possible (the theorem's guarantee)")
    for spare in (0, 3, 7, 10, 15, 20, 30, 40):
        lost = [
            np.vectorize(wrong)(most_rivals(t, r), (own + spare).astype(int)) for r in receivers
        ]
        print(f"  {spare:2} spare bits: " + " ".join(f"{1 - x.mean():6.1%}" for x in lost))
    reworded = 1 - sent_as(t, own + MARGIN, (Receiver.REWORDED,))[1]
    print("P10 reworded, 7 spare bits", interval(mean_of(reworded), t.scenes))
    print("text with gaps: how sure, letters sent, then exact | tokens right")
    for k, first in enumerate(t.run.scenes[0].sent[0].gapped):
        rows = [[s.gapped[k] for s in r.sent] for r in t.run.scenes]
        sent = np.array([[g.letters_sent for g in row] for row in rows])
        exact = [
            np.array(
                [
                    [g.texts[r] == s.message.text for g, s in zip(row, scene.sent, strict=True)]
                    for row, scene in zip(rows, t.run.scenes, strict=True)
                ]
            ).mean()
            for r in receivers
        ]
        right = {r: np.array([[g.right[r] for g in row] for row in rows]) for r in receivers}
        print(
            f"  {first.sure:.1f} {sent.sum() / dense.sum():5.1%} "
            + " ".join(f"{e:6.1%}" for e in exact)
            + " | "
            + " ".join(f"{right[r].mean():6.1%}" for r in receivers)
        )
        if first.sure == 0.5:
            print("P11 lacks, tokens right", interval(mean_of(right[Receiver.LACKS]), t.scenes))


def slack_section(t: Table) -> None:
    print("\n## Robust code: the extra bits for at most 1% errors")
    same = t.surprise(Receiver.SAME)
    gaps, extras = [], []
    for r in MISMATCHED:
        needed = np.vectorize(needed_bits)(t.rivals(r)).astype(float)
        gap, extra = t.surprise(r) - same, needed - same
        gaps.append(gap)
        extras.append(extra)
        print(
            f"{r:9} gap {interval(mean_of(gap), t.scenes)}, 95th percentile"
            f" {np.percentile(gap, 95):.1f}, largest {gap.max():.1f};"
            f" extra needed {interval(mean_of(extra), t.scenes)}"
        )
    gap, extra = np.concatenate(gaps, axis=1), np.concatenate(extras, axis=1)
    print("P5 slope", interval(slope(gap, extra), t.scenes))
    bound = gap + math.log2(1 / TARGET) + 1
    print(f"   above the theorem's bound: {np.mean(extra > bound):.1%}")
    print(f"   mean distance below the bound: {np.mean(bound - extra):.1f} bits")
    print(f"   correlation {np.corrcoef(gap.ravel(), extra.ravel())[0, 1]:.3f}")
    print("\n## Whole distributions: gap of messages drawn from the sender")
    for r in MISMATCHED:
        means = np.array([np.mean(s.gaps[r]) for s in t.run.scenes])
        tops = np.array([np.max(np.abs(s.gaps[r])) for s in t.run.scenes])
        print(
            f"P9 {r:9} mean {interval(mean_of(means), t.scenes)}, mean of the largest"
            f" {tops.mean():.1f}; largest over twice the mean in {np.mean(tops > 2 * means):.0%}"
        )


type Plan = Callable[[int], tuple[Array, Array]]


def sent_as(t: Table, bits: Array, receivers: tuple[Receiver, ...]) -> tuple[Array, Array]:
    """Bits and failures of a one-way message, averaged over the receivers."""
    results: list[NDArray[np.object_]] = [
        np.vectorize(one_way, otypes=[object])(t.rivals(r), bits.astype(int)) for r in receivers
    ]
    return averaged(results)


def averaged(results: list[NDArray[np.object_]]) -> tuple[Array, Array]:
    bits = np.mean([np.vectorize(_bits)(x) for x in results], axis=0)
    return bits, np.mean([np.vectorize(_failure)(x) for x in results], axis=0)


def _bits(exchange: Exchange) -> float:
    return exchange.bits


def _failure(exchange: Exchange) -> float:
    return exchange.failure


def fact_first(t: Table, margin: int) -> tuple[Array, Array, Array]:
    """Bits of the fact, bits of each message, and failures of each message."""
    fact_bits = np.ceil(t.fact_surprise(Receiver.LACKS)) + margin
    bits = np.ceil(t.surprise(Receiver.SAME)) + margin
    failures = []
    for before, after in ((Receiver.LACKS, Receiver.SAME), (Receiver.STALE, Receiver.TOLD)):
        lost = np.vectorize(wrong)(t.fact_rivals(before), fact_bits.astype(int))[:, None]
        failures.append(
            1 - (1 - lost) * (1 - np.vectorize(wrong)(t.rivals(after), bits.astype(int)))
        )
    return fact_bits, bits, np.mean(failures, axis=0)


def least_margin(plan: Plan) -> int:
    margin = 0
    while plan(margin)[1].mean() > TARGET:
        margin += 1
    return margin


def repair_section(t: Table) -> None:
    print("\n## Repairs: receiver lacks the fact or has the old one, at most 1% errors")
    own = np.ceil(t.surprise(Receiver.SAME))
    scene_only = np.ceil(t.surprise(Receiver.LACKS))
    hardest = np.ceil(np.max([t.surprise(r) for r in IMAGINED], axis=0))
    plans: dict[str, Plan] = {
        "margin": lambda s: sent_as(t, own + s, UNKNOWN),
        "write for the one who lacks it": lambda s: sent_as(t, scene_only + s, UNKNOWN),
        "cover all": lambda s: sent_as(t, hardest + s, UNKNOWN),
        "state the fact, 1 message": lambda s: _with_fact(fact_first(t, s), 1),
        "state the fact, 3 messages": lambda s: _with_fact(fact_first(t, s), 3),
    }
    checked = averaged(
        [
            np.vectorize(with_check, otypes=[object])(
                t.rivals(r), (own + MARGIN).astype(int), STEP, CHECK
            )
            for r in UNKNOWN
        ]
    )
    costs = {}
    for name, plan in plans.items():
        margin = least_margin(plan)
        bits, failures = plan(margin)
        costs[name] = bits
        print(
            f"{name:32} margin {margin:3} bits {interval(mean_of(bits), t.scenes)}"
            f" errors {failures.mean():.2%}"
        )
    print(
        f"{'check back':32} margin {MARGIN:3} bits {interval(mean_of(checked[0]), t.scenes)}"
        f" errors {checked[1].mean():.2%}"
    )
    for name, bits in costs.items():
        print(f"P7 {name} minus check back {interval(mean_of(bits - checked[0]), t.scenes)}")
    for n in (1, 3):
        difference = (
            costs[f"state the fact, {n} message{'s' if n > 1 else ''}"]
            - costs["write for the one who lacks it"]
        )
        print(
            f"P8 state the fact minus write for the one who lacks it, {n}:",
            interval(mean_of(difference), t.scenes),
        )
    fact_bits, bits, _ = fact_first(t, MARGIN)
    saved = float((scene_only + MARGIN - bits).mean())
    print(f"the fact costs {fact_bits.mean():.1f} bits and saves {saved:.1f} for each message")
    print("\n## What the sender believes (row) and what is true (column): errors, 7-bit margin")
    for believed in IMAGINED:
        budget = np.ceil(t.surprise(believed)) + MARGIN
        row = [sent_as(t, budget, (actual,))[1].mean() for actual in IMAGINED]
        print(f"{believed:9} {budget.mean():5.1f} bits ", " ".join(f"{x:6.1%}" for x in row))


def unplanned_section(t: Table) -> None:
    print("\n## Not planned: margin against check back, by who the receiver may be")
    own = np.ceil(t.surprise(Receiver.SAME))
    groups = {"lacks or stale": UNKNOWN, "same, lacks, stale or other": IMAGINED}
    for name, group in groups.items():
        counts = {"estimate": [t.rivals(r) for r in group]}
        counts["most possible"] = [most_rivals(t, r) for r in group]
        for source, rival_counts in counts.items():
            margin = 0
            while _mean_loss(rival_counts, own + margin) > TARGET:
                margin += 1
            line = []
            for first, step, check in ((7, 8, 8), (0, 8, 8)):
                bits, failures = averaged(
                    [
                        np.vectorize(with_check, otypes=[object])(
                            c, (own + first).astype(int), step, check
                        )
                        for c in rival_counts
                    ]
                )
                line.append(f"check from {first}: {bits.mean():.1f} ({failures.mean():.2%})")
            print(
                f"{name}, {source}: margin {margin} {own.mean() + margin:.1f}; " + ", ".join(line)
            )
    saved = (t.surprise(Receiver.LACKS) - t.surprise(Receiver.SAME)).mean()
    print(f"messages before the fact pays: {t.fact_surprise(Receiver.LACKS).mean() / saved:.0f}")


def _mean_loss(rival_counts: list[Array], bits: Array) -> float:
    return float(np.mean([np.vectorize(wrong)(c, bits.astype(int)).mean() for c in rival_counts]))


def _with_fact(plan: tuple[Array, Array, Array], messages: int) -> tuple[Array, Array]:
    """Share the fact's bits among the messages that follow it."""
    fact_bits, bits, failures = plan
    return bits + fact_bits[:, None] / messages, failures


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    run = RunRecord.model_validate_json(parser.parse_args().run.read_text())
    table = Table(run)
    print(f"# {run.model}, {table.scenes} scenes")
    cost_section(table)
    reading_section(table)
    redundancy_section(table)
    slack_section(table)
    repair_section(table)
    unplanned_section(table)


if __name__ == "__main__":
    main()
