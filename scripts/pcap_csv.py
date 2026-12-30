"""Turns a .pcap from one of the capture scripts into the .csv the analysis reads.

This runs on the workstation, never on the Host or Target. tshark needs enough
memory to interrupt the music on a 1 GB Pi, and any extra work there disturbs
what is being measured.
"""
import os
import shutil
import subprocess
import sys

FIELDS = ('frame.time_epoch', 'frame.time_relative', 'frame.len', 'eth.src', 'eth.dst',
          'eth.type', 'ip.src', 'ip.proto', 'ipv6.nxt', 'tcp.srcport', 'tcp.dstport',
          'tcp.seq', 'tcp.len', 'tcp.window_size', 'tcp.analysis.retransmission',
          'tcp.analysis.zero_window')


def ensure_csv(filename):
    """Returns a .csv path: the file itself, or one made beside a .pcap."""
    if not filename.lower().endswith('.pcap'):
        return filename
    if not os.path.exists(filename):
        sys.exit(f"Error: File '{filename}' not found.")
    if not shutil.which('tshark'):
        sys.exit('Error: tshark is needed to read .pcap files. Please install it.')
    csv_name = os.path.splitext(filename)[0] + '.csv'
    # occurrence=f: one value per field. Without it, packets that repeat a field
    # (an ICMP error quoting an inner IP header) break the CSV column count.
    command = ['tshark', '-r', filename, '-T', 'fields', '-E', 'header=y',
               '-E', 'separator=,', '-E', 'occurrence=f']
    for field in FIELDS:
        command += ['-e', field]
    with open(csv_name, 'w', encoding='utf-8') as output:
        subprocess.run(command, stdout=output, check=True)
    return csv_name
