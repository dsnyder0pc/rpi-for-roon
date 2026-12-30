#!/usr/bin/env python3
"""
Draw SlimProto, RAAT and Diretta side by side.

Takes two runs of capture_comparison.sh on the same Diretta Host, one with each
player. The players are drawn from their own runs. Diretta was captured in both,
so the figure uses both: the rows and frame lanes show the RAAT run, the curves
show each run, and the printed Diretta figures are the worse of the two.
"""
import argparse

import matplotlib.pyplot as plt
import numpy as np

from analyze_benchmark import group_into_cycles
from analyze_comparison import (INK, INK_SOFT, busiest, explain, load_pair, style, throughput)

COLORS = {'SlimProto': '#f47230', 'RAAT': '#00b894', 'Diretta': '#257de0'}
TITLES = {'SlimProto': 'SlimProto', 'RAAT': 'RAAT (Roon)', 'Diretta': 'Diretta'}
BIN_CYCLES = 7           # throughput step, in whole Diretta cycles
MOMENT = 0.010           # window for the "busiest moment" figure, seconds


class Link:
    """One traffic stream and the figures quoted for it."""

    def __init__(self, df, duration):
        self.df = df
        self.duration = duration
        self.gaps = df['t'].diff().dropna().values
        self.average = df['frame.len'].sum() * 8 / 1e6 / duration
        self.peak = busiest(df, [MOMENT], duration)[0]
        self.silence = self.gaps.max() * 1e3


def load_run(input_csv, output_csv):
    """Returns (player link, Diretta link) for one capture run."""
    _, data, out, _ = load_pair(input_csv, output_csv)
    cycle, _ = group_into_cycles(out, 't', 'frame.len')
    duration = out['t'].iloc[-1]
    return Link(data, duration), Link(cycle.reset_index(drop=True), duration)


def plot_rows(axes, links, start, span):
    """Data rate of each link over a few seconds, all on one scale."""
    cycle = links['Diretta'].df['t']
    period = cycle.diff().median()
    width = BIN_CYCLES * period
    for ax, (name, link) in zip(axes, links.items()):
        origin = start
        if name == 'Diretta':     # edges midway between frames: whole cycles per bin
            origin = cycle.iloc[np.searchsorted(cycle, start)] - period / 2
        edges, rate = throughput(link.df, origin, width, origin + span + width)
        ax.stairs(rate, edges - origin, color=COLORS[name], fill=True, alpha=0.3)
        ax.stairs(rate, edges - origin, color=COLORS[name], linewidth=1.5)
        style(ax, '', 'Mbps')
        ax.text(0.008, 0.93, TITLES[name], transform=ax.transAxes, fontsize=13, weight='bold',
                color=INK, va='top',
                bbox={'facecolor': 'white', 'edgecolor': 'none', 'alpha': 0.85, 'pad': 2})
    axes[0].set_xlim(0, span)
    axes[0].set_ylim(bottom=0)
    axes[0].set_title(f'Data rate over {span:g} seconds, in {width * 1e3:.3g} ms steps',
                      loc='left', fontsize=11, color=INK)
    axes[-1].set_xlabel('Seconds', color=INK_SOFT)


def write_figures(axes, links):
    """Puts the two headline numbers beside each row."""
    for ax, link in zip(axes, links.values()):
        ax.axis('off')
        for x, value, label in (
                (0.02, f'{link.peak:.0f}×' if link.peak >= 10 else f'{link.peak:.2f}×', f'its average in its\nbusiest {MOMENT * 1e3:.0f} ms'),
                (0.55, f'{link.silence:.0f} ms' if link.silence >= 10 else f'{link.silence:.2f} ms', 'longest\nsilence')):
            ax.text(x, 0.72, value, transform=ax.transAxes, fontsize=21, color=INK, va='center')
            ax.text(x, 0.50, label, transform=ax.transAxes, fontsize=10, color=INK_SOFT, va='top')


def plot_lanes(ax, links, span):
    """Every frame as a tick, around each player's largest burst."""
    for lane, (name, link) in enumerate(reversed(links.items())):
        t = link.df['t'].values
        total = np.concatenate(([0], np.cumsum(link.df['frame.len'].values)))
        inside = t < link.duration - span
        first = np.flatnonzero(inside)
        held = total[np.searchsorted(t, t[first] + span)] - total[first]
        begin = t[first[held.argmax()]] - span * 0.05
        shown = t[(t >= begin) & (t <= begin + span)]
        ax.vlines((shown - begin) * 1e3, lane - 0.36, lane + 0.36,
                  color=COLORS[name], linewidth=1)
    style(ax, f'Every frame in {span * 1e3:.0f} ms', None, 'Milliseconds')
    explain(ax, 'Steady = even ticks.  Bursty = solid blocks and empty space.')
    ax.set_yticks(range(len(links)), list(reversed(links)), color=INK, fontsize=10.5)
    ax.set_xlim(0, span * 1e3)
    ax.grid(axis='y', visible=False)


def plot_moments(ax, links, other_diretta):
    """Peak-to-average ratio against window length, for every link."""
    spans = np.logspace(-4, 0, 81)
    top = 1
    for name, link, line in [(n, lk, '-') for n, lk in links.items()] + [
            ('Diretta', other_diretta, ':')]:
        ratio = busiest(link.df, spans, link.duration)
        top = max(top, ratio.max())
        ax.plot(spans * 1e3, ratio, color=COLORS[name], linewidth=2, linestyle=line,
                label=name if line == '-' else None)
        if line == '-':
            ax.fill_between(spans * 1e3, 1, ratio, color=COLORS[name], alpha=0.12, linewidth=0)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlim(0.1, 1000)
    ax.set_ylim(0.65, 1.6 * top)
    ax.xaxis.set_major_formatter('{x:g}')
    ax.yaxis.set_major_formatter('{x:g}×')
    ax.axhline(1, color=INK_SOFT, linewidth=1)
    ax.text(0.12, 0.92, '1× = perfectly steady', fontsize=9.5, color=INK, va='top')
    style(ax, 'How hard each link works in its busiest moment', 'Peak ÷ average data rate',
          'Length of the moment (ms)')
    explain(ax, 'Steady = drops quickly to 1×.  Bursty = stays high.')
    ax.legend(frameon=False, loc='upper right', labelcolor=INK)


def main():
    """Parses arguments, prints the figures and writes the image."""
    parser = argparse.ArgumentParser(description='Three-way comparison of two capture runs')
    parser.add_argument('slimproto_csv')
    parser.add_argument('slimproto_diretta_csv', help='diretta_output_* from the same run')
    parser.add_argument('raat_csv')
    parser.add_argument('raat_diretta_csv', help='diretta_output_* from the same run')
    parser.add_argument('-o', '--output', default='three_way_comparison.png')
    parser.add_argument('--start', type=float, default=15.0, help='Start of the top view, s')
    parser.add_argument('--span', type=float, default=3.0, help='Length of the top view, s')
    parser.add_argument('--lane', type=float, default=120.0, help='Length of the frame view, ms')
    args = parser.parse_args()

    slim, diretta_slim = load_run(args.slimproto_csv, args.slimproto_diretta_csv)
    raat, diretta_raat = load_run(args.raat_csv, args.raat_diretta_csv)
    links = {'SlimProto': slim, 'RAAT': raat, 'Diretta': diretta_raat}

    print(f"{'':<26}{'avg Mbps':>9}{'peak/avg':>10}{'silence ms':>12}{'median gap us':>15}"
          f"{'SD us':>10}")
    for label, link in (('SlimProto', slim), ('RAAT', raat),
                        ('Diretta (SlimProto run)', diretta_slim),
                        ('Diretta (RAAT run)', diretta_raat)):
        print(f"{label:<26}{link.average:>9.2f}{link.peak:>10.2f}{link.silence:>12.2f}"
              f"{np.median(link.gaps) * 1e6:>15.2f}{link.gaps.std() * 1e6:>10.2f}")

    # Quote the worse of the two Diretta runs beside its row.
    diretta_raat.peak = max(diretta_raat.peak, diretta_slim.peak)
    diretta_raat.silence = max(diretta_raat.silence, diretta_slim.silence)

    fig = plt.figure(figsize=(14, 12), facecolor='white', layout='constrained')
    fig.suptitle('Two bursty players in, one steady stream out',
                 fontsize=17, color=INK, x=0.01, ha='left')
    upper, lower = fig.subfigures(2, 1, height_ratios=[1.35, 1])
    grid = upper.subplots(3, 2, sharex='col', sharey='col', width_ratios=[3, 1])
    plot_rows(grid[:, 0], links, args.start, args.span)
    write_figures(grid[:, 1], links)
    left, right = lower.subplots(1, 2)
    plot_lanes(left, links, args.lane / 1e3)
    plot_moments(right, links, diretta_slim)
    fig.supxlabel(
        'SlimProto and RAAT: arriving at the Diretta Host from the server, in separate runs. '
        'Diretta: leaving the Host for the Target.\n'
        'Diretta was captured in both runs; its numbers are the worse of the two, and the dotted '
        'curve is the SlimProto run.', fontsize=9.5, color=INK_SOFT)
    fig.savefig(args.output, dpi=110)
    print(f"\n✅ Graph generated: {args.output}")


if __name__ == "__main__":
    main()
