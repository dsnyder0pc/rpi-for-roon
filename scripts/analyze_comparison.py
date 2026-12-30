#!/usr/bin/env python3
"""
Compare what arrives at a Diretta Host with what it sends to the Target.

Reads the two captures written by capture_comparison.sh (.pcap, or a .csv made
from one earlier): the player's input
from the LAN (RAAT or SlimProto) and the Diretta output. Prints a summary of
each and draws them on one clock, so a burst arriving can be lined up with
what the Host was sending at that same moment.

Captures made before the script recorded absolute time still load, but their
two time axes are then only aligned to within the start-up offset.
"""
import argparse
import os
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analyze_benchmark import group_into_cycles, split_audio_and_control
from pcap_csv import ensure_csv

COLOR_INPUT = '#f47230'
COLOR_OUTPUT = '#257de0'
INK = '#191919'
INK_SOFT = '#666666'

BIN_TARGET = 0.010       # throughput bin, rounded to whole Diretta cycles
BURST_GAP = 0.002        # a longer silence than this ends an input burst
SPECTRUM_STEP = 25e-6    # 40,000 samples/s, so the spectrum reaches 20 kHz
AUDIO_BAND = (20.0, 20000.0)

SOURCE_NAMES = {'raat': 'RAAT', 'slimproto': 'SlimProto'}


def load_csv(filename):
    """Loads one capture and adds a 't' column in seconds."""
    if not os.path.exists(filename):
        sys.exit(f"Error: File '{filename}' not found.")
    filename = ensure_csv(filename)
    df = pd.read_csv(filename)
    df.columns = df.columns.str.strip().str.lower()
    # Subtract the whole second before anything else: a float cannot hold an
    # epoch time to better than about 0.2 us, so parse the digits separately.
    if 'frame.time_epoch' in df.columns:
        text = pd.read_csv(filename, usecols=['frame.time_epoch'], dtype=str)
        parts = text['frame.time_epoch'].str.split('.', n=1, expand=True)
        df['second'] = parts[0].astype('int64')
        df['t'] = ('0.' + parts[1]).astype(float)
    else:
        df['second'] = 0
        df['t'] = df['frame.time_relative']
    return df


def dominant_sender(df, column):
    """Keeps only the frames from whichever address sent the most bytes."""
    if column not in df.columns:
        return df
    return df[df[column] == df.groupby(column)['frame.len'].sum().idxmax()]


def load_pair(input_csv, output_csv):
    """Loads both captures, on one clock and trimmed to their overlap.

    Returns (input_all, input_data, output_audio, aligned).
    """
    inp, out = load_csv(input_csv), load_csv(output_csv)
    aligned = 'frame.time_epoch' in inp.columns and 'frame.time_epoch' in out.columns
    for df in (inp, out):
        base = min(inp['second'].iloc[0], out['second'].iloc[0]) if aligned \
            else df['second'].iloc[0]
        df['t'] += df['second'] - base

    out = dominant_sender(out, 'eth.src')
    out, _ = split_audio_and_control(out, 'frame.len')

    start = max(inp['t'].iloc[0], out['t'].iloc[0])
    end = min(inp['t'].iloc[-1], out['t'].iloc[-1])
    for df in (inp, out):
        df['t'] -= start
    inp = inp[inp['t'].between(0, end - start)]
    out = out[out['t'].between(0, end - start)]

    data = dominant_sender(inp, 'ip.src')
    if 'tcp.len' in data.columns:
        data = data[data['tcp.len'] > 0]
    else:
        data = data[data['frame.len'] > 100]   # older files: skip bare ACKs
    return inp, data, out, aligned


def find_bursts(data):
    """Groups input frames that are separated by less than BURST_GAP."""
    new_burst = data['t'].diff() > BURST_GAP
    return data.groupby(new_burst.cumsum()).agg(
        start=('t', 'first'), end=('t', 'last'), size=('frame.len', 'sum'))


def check_sequence(data):
    """Counts (holes, needless repeats) in the TCP sequence numbers.

    A server also resends data that did arrive, when the acknowledgement is
    slow because the player's buffer is full. tshark calls that a suspected
    retransmission, but only a hole in the sequence means a packet was lost.
    """
    holes = repeats = 0
    for _, flow in data.groupby(['tcp.srcport', 'tcp.dstport']):
        end = flow['tcp.seq'] + flow['tcp.len']
        seen = end.cummax().shift()
        holes += int((flow['tcp.seq'] > seen).sum())
        repeats += int((end <= seen).sum())
    return holes, repeats


def throughput(df, origin, width, duration):
    """Returns (bin edges, Mbps per bin)."""
    edges = np.arange(origin, duration, width)
    sums, _ = np.histogram(df['t'], bins=edges, weights=df['frame.len'])
    return edges, sums * 8 / 1e6 / width


def spectrum(df, duration):
    """Returns (frequency, power) of the byte rate, in Mbps squared per line.

    The powers over a band add up to that band's mean-square variation. The
    average rate itself (0 Hz) is left out.
    """
    count = int(duration / SPECTRUM_STEP)
    sums, _ = np.histogram(df['t'], bins=count, range=(0, count * SPECTRUM_STEP),
                           weights=df['frame.len'])
    lines = np.fft.rfft(sums * 8 / 1e6 / SPECTRUM_STEP) / count
    freq = np.fft.rfftfreq(count, SPECTRUM_STEP)
    return freq[1:], 2 * np.abs(lines[1:]) ** 2


def band_rms(freq, power, low, high):
    """RMS variation of the byte rate between two frequencies, in Mbps."""
    return np.sqrt(power[(freq >= low) & (freq < high)].sum())


def print_summary(name, inp, data, out, cycle, duration, spectra):
    """Prints the numbers behind the figure."""
    bursts = find_bursts(data)
    gaps = data['t'].diff().dropna()
    cycles = cycle['t'].diff().dropna() * 1e6

    print(f"\n--- {name} input ({duration:.1f} s) ---")
    print(f"Average rate:          {data['frame.len'].sum() * 8 / 1e6 / duration:.2f} Mbps")
    print(f"Data frames:           {len(data):,}")
    print(f"Bursts:                {len(bursts):,} (split at silences over "
          f"{BURST_GAP * 1e3:.0f} ms)")
    print(f"  Largest burst:       {bursts['size'].max() / 1e3:.0f} kB in "
          f"{(bursts['end'] - bursts['start'])[bursts['size'].idxmax()] * 1e3:.1f} ms")
    print(f"  Longest silence:     {gaps.max() * 1e3:.0f} ms")
    print(f"Time in silences:      {gaps[gaps > BURST_GAP].sum() / duration * 100:.1f} %")
    if 'tcp.analysis.zero_window' in inp.columns:
        paused = inp['tcp.analysis.zero_window'].notna().sum()
        print(f"Zero-window packets:   {paused} (buffer full: the Host paused the server)")
    if 'tcp.seq' in data.columns:
        holes, repeats = check_sequence(data)
        print(f"Missing data:          {holes} hole(s) in the TCP sequence")
        print(f"Resent needlessly:     {repeats} segment(s) the Host already had")

    print("\n--- Diretta output ---")
    print(f"Average rate:          {out['frame.len'].sum() * 8 / 1e6 / duration:.2f} Mbps")
    print(f"Cycles:                {len(cycle):,}")
    print(f"Interval:              median {cycles.median():.2f} us, SD {cycles.std():.2f} us")
    print(f"Shortest / longest:    {cycles.min():.1f} / {cycles.max():.1f} us")

    # Diretta's own frame rate and its multiples are the lines in its spectrum,
    # so also show the part of the audio band that lies under the first of them.
    below = 0.9e6 / cycles.median()
    print("\n--- Variation of the byte rate (RMS, Mbps) ---")
    for label, low, high in (('Below 20 Hz', 0, AUDIO_BAND[0]), (f'20 Hz - {below:.0f} Hz', AUDIO_BAND[0], below),
                             ('20 Hz - 20 kHz', *AUDIO_BAND)):
        before, after = (band_rms(*s, low, high) for s in spectra)
        print(f"{label:<22} input {before:7.2f}   output {after:7.2f}   "
              f"({20 * np.log10(after / before):+.1f} dB)")


def style(ax, title, ylabel=None, xlabel=None):
    """Applies the common look."""
    ax.set_title(title, loc='left', fontsize=11, color=INK)
    ax.set_ylabel(ylabel or '', color=INK_SOFT)
    ax.set_xlabel(xlabel or '', color=INK_SOFT)
    ax.tick_params(colors=INK_SOFT, length=0)
    ax.grid(True, color='#e6e6e6', linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color('#bbbbbb')


def explain(ax, text):
    """Adds a line under the title that says how to read the chart."""
    ax.set_title(ax.get_title(loc='left'), loc='left', fontsize=11, color=INK, pad=24)
    ax.text(0, 1.025, text, transform=ax.transAxes, fontsize=10, color=INK_SOFT)


def point_out(ax, text, point, text_at, align='center'):
    """Labels one feature of a chart; text_at is in axes fractions."""
    ax.annotate(text, xy=point, xytext=text_at, textcoords='axes fraction',
                ha=align, va='center', fontsize=9.5, color=INK,
                arrowprops={'arrowstyle': '->', 'color': INK_SOFT})


def plot_rates(axes, name, data, out, cycle, view):
    """Throughput of both links over the same few seconds."""
    period = cycle['t'].diff().median()
    width = period * max(1, round(BIN_TARGET / period))
    # Edges fall midway between Diretta frames, so every bin holds whole cycles
    # and a frame a microsecond early or late cannot change bins.
    first = cycle['t'].iloc[np.searchsorted(cycle['t'], view[0])] - period / 2
    for ax, df, color, title in (
            (axes[0], data, COLOR_INPUT, f'{name} arriving from the server'),
            (axes[1], out, COLOR_OUTPUT, 'Diretta leaving for the Target')):
        edges, rate = throughput(df, first, width, view[1] + width)
        ax.stairs(rate, edges, color=color, fill=True, alpha=0.25)
        ax.stairs(rate, edges, color=color, linewidth=1.5)
        style(ax, f'{title}: data rate in {width * 1e3:.3g} ms steps', 'Mbps')
    axes[0].set_xlim(edges[0], edges[-1])
    axes[0].set_ylim(bottom=0)
    axes[1].set_xlabel('Time (s)', color=INK_SOFT)


def plot_frames(axes, name, data, out, view):
    """Every frame on both links during a few milliseconds."""
    for ax, df, color, title in (
            (axes[0], data, COLOR_INPUT, f'{name}: each data frame'),
            (axes[1], out, COLOR_OUTPUT, 'Diretta: each frame')):
        part = df[df['t'].between(*view)]
        ax.vlines((part['t'] - view[0]) * 1e3, 0, part['frame.len'], color=color, linewidth=1.2)
        style(ax, f'{title} in {(view[1] - view[0]) * 1e3:.0f} ms around one burst '
              f'({len(part)} frames)', 'Frame size (bytes)')
    axes[0].set_xlim(0, (view[1] - view[0]) * 1e3)
    axes[0].set_ylim(0, 1.1 * max(data['frame.len'].max(), out['frame.len'].max()))
    axes[1].set_xlabel(f'Milliseconds after t = {view[0]:.4f} s', color=INK_SOFT)


def plot_silences(ax, name, data, cycle, duration):
    """Share of the capture spent in silences of each length."""
    edges = np.logspace(-3, 3, 61)
    for df, color, label, hatch in ((data, COLOR_INPUT, name, None),
                                    (cycle, COLOR_OUTPUT, 'Diretta', '//')):
        gaps = df['t'].diff().dropna().values
        share, _ = np.histogram(gaps * 1e3, bins=edges, weights=gaps / duration * 100)
        ax.stairs(share, edges, color=color, fill=True, alpha=0.35, hatch=hatch, label=label)
        ax.stairs(share, edges, color=color, linewidth=1.5)
    ax.set_xscale('log')
    ax.set_xlim(0.01, 1000)
    ax.set_ylim(0, 112)
    style(ax, 'How long each link stays silent between frames', '% of the capture',
          'Length of silence (ms)')
    explain(ax, 'Steady = one tall, narrow bar.  Bursty = spread out, with long silences to the right.')
    ax.legend(frameon=False, loc='upper left', labelcolor=INK)

    steady = cycle['t'].diff().median() * 1e3
    longest = data['t'].diff().max() * 1e3
    point_out(ax, f'Diretta: steady,\na frame every {steady:.3g} ms', (steady * 1.05, 80),
              (0.62, 0.80), 'left')
    # Point at the tallest input bar, where that link spends most of its time.
    gaps = data['t'].diff().dropna().values * 1e3
    share, _ = np.histogram(gaps, bins=edges, weights=gaps / duration / 10)
    top = share.argmax()
    point_out(ax, f'{name}: bursty, with\nsilences up to {longest:.0f} ms',
              (np.sqrt(edges[top] * edges[top + 1]), share[top]), (0.62, 0.66), 'left')


def busiest(df, spans, duration):
    """Peak-to-average ratio of the data rate, for each window length.

    For every length, finds the window anywhere in the capture that holds the
    most bytes and divides by what an average window of that length holds.
    """
    t = df['t'].values
    total = np.concatenate(([0], np.cumsum(df['frame.len'].values)))
    average = total[-1] / duration
    first = np.arange(len(t))
    return np.array([(total[np.searchsorted(t, t + span)] - total[first]).max()
                     / (average * span) for span in spans])


def plot_busiest(ax, name, data, cycle, duration):
    """How far each link's busiest moment rises above its own average."""
    spans = np.logspace(-4, 0, 81)
    peaks = {}
    for df, color, label, line in ((data, COLOR_INPUT, name, '-'),
                                   (cycle, COLOR_OUTPUT, 'Diretta', '--')):
        peaks[label] = busiest(df, spans, duration)
        ax.fill_between(spans * 1e3, 1, peaks[label], color=color, alpha=0.2, linewidth=0)
        ax.plot(spans * 1e3, peaks[label], color=color, linewidth=2, linestyle=line, label=label)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlim(0.1, 1000)
    ax.set_ylim(0.7, 1.6 * peaks[name].max())
    ax.xaxis.set_major_formatter('{x:g}')
    ax.yaxis.set_major_formatter('{x:g}×')
    ax.axhline(1, color=INK_SOFT, linewidth=1)
    ax.text(0.12, 0.93, '1× = perfectly steady', fontsize=9.5, color=INK, va='top')
    style(ax, 'How hard each link works in its busiest moment', 'Peak ÷ average data rate',
          'Length of the moment (ms)')
    explain(ax, 'Steady = drops quickly to 1×.  Bursty = stays high.')
    ax.legend(frameon=False, loc='upper right', labelcolor=INK)

    at = np.abs(spans - 0.010).argmin()
    for label, text_at in ((name, (0.60, 0.78)), ('Diretta', (0.43, 0.235))):
        point_out(ax, f'{label}: {peaks[label][at]:.2g}× its average\nin its busiest 10 ms',
                  (spans[at] * 1e3, peaks[label][at]), text_at)


def main():
    """Parses arguments, prints the summary and writes the figure."""
    parser = argparse.ArgumentParser(
        description='Compare a player\'s network input with the Diretta output')
    parser.add_argument('input_csv', help='Input capture (raat_input_* or slimproto_input_*)')
    parser.add_argument('diretta_csv', help='Output capture (diretta_output_*)')
    parser.add_argument('-o', '--output', help='Image path (default: <input>_comparison.png)')
    parser.add_argument('--start', type=float, default=15.0,
                        help='Where the seconds-long view starts (default 15)')
    parser.add_argument('--span', type=float, default=2.0,
                        help='How many seconds it shows (default 2)')
    parser.add_argument('--zoom', type=float, default=12.0,
                        help='Length of the frame-by-frame view in ms (default 12)')
    args = parser.parse_args()

    prefix = os.path.basename(args.input_csv).split('_')[0].lower()
    name = SOURCE_NAMES.get(prefix, 'Input')

    inp, data, out, aligned = load_pair(args.input_csv, args.diretta_csv)
    cycle, _ = group_into_cycles(out, 't', 'frame.len')
    duration = out['t'].iloc[-1]
    if args.start + args.span > duration:
        sys.exit(f"Error: the capture is only {duration:.1f} s long; use --start and --span.")
    spectra = [spectrum(df, duration) for df in (data, cycle)]
    print_summary(name, inp, data, out, cycle, duration, spectra)

    # Zoom on the largest burst inside the seconds-long view.
    view = (args.start, args.start + args.span)
    bursts = find_bursts(data)
    shown = bursts[bursts['start'].between(*view)]
    if shown.empty:
        sys.exit("Error: no input arrived in that view; choose another --start.")
    peak = shown.loc[shown['size'].idxmax()]
    middle = (peak['start'] + peak['end']) / 2
    zoom = (middle - args.zoom / 2000, middle + args.zoom / 2000)

    fig = plt.figure(figsize=(14, 15), facecolor='white', layout='constrained')
    rates, frames, bottom = fig.subfigures(3, 1, height_ratios=[1, 1, 0.8])
    fig.suptitle(f'{name} input vs. Diretta output, both captured on the Diretta Host',
                 fontsize=15, color=INK)
    plot_rates(rates.subplots(2, 1, sharex=True, sharey=True), name, data, out, cycle, view)
    plot_frames(frames.subplots(2, 1, sharex=True, sharey=True), name, data, out, zoom)
    left, right = bottom.subplots(1, 2)
    plot_silences(left, name, data, cycle, duration)
    plot_busiest(right, name, data, cycle, duration)
    if not aligned:
        print("\n⚠ These files carry no absolute time, so the input and output axes "
              "may be offset.")
        fig.supxlabel('No absolute time in these files: input and output may be offset.',
                      fontsize=10, color=INK_SOFT)

    output = args.output or os.path.splitext(args.input_csv)[0] + '_comparison.png'
    fig.savefig(output, dpi=110)
    print(f"\n✅ Graph generated: {output}")


if __name__ == "__main__":
    main()
