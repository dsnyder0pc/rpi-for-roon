#!/bin/bash

# --- Target Configuration ---
CAPTURE_INTERFACE="end0"
CAPTURE_DURATION=60           # 60 seconds is plenty to catch seven or eight 8s cycles
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
OUTPUT_PCAP="target_noise_${TIMESTAMP}.pcap"

echo "--- Target Environment ---"
if [ -f "/sys/class/net/${CAPTURE_INTERFACE}/address" ]; then
    TARGET_MAC=$(cat /sys/class/net/${CAPTURE_INTERFACE}/address)
    echo "Target Interface: ${CAPTURE_INTERFACE} ($TARGET_MAC)"
else
    echo "Error: Interface ${CAPTURE_INTERFACE} not found."
    exit 1
fi
echo "--------------------------"

# Ensure root privileges safely
until sudo id; do
  echo "Privilege escalation required. Please try again."
done

# Verify dependencies (Audiolinux/Arch and Debian/Ubuntu support)
if ! command -v tcpdump &> /dev/null; then
    echo "Installing tcpdump..."
    if command -v pacman &> /dev/null; then
        sudo pacman -Sy --noconfirm --needed tcpdump
    elif command -v apt-get &> /dev/null; then
        sudo apt-get update && sudo apt-get install -y tcpdump
    else
        echo "Error: package manager not supported. Please install tcpdump manually."
        exit 1
    fi
fi

echo "▶️  Starting ${CAPTURE_DURATION}s header capture on ${CAPTURE_INTERFACE}..."
echo "    (Filtering out SSH to isolate background traffic)"

# Capture headers only, ignoring your active SSH terminal
timeout "${CAPTURE_DURATION}" sudo tcpdump -i "${CAPTURE_INTERFACE}" -s 128 -w "${OUTPUT_PCAP}" -n 'not port 22' &

PID=$!
wait "$PID"

echo "✅ Capture complete: ${OUTPUT_PCAP}"

# Not converted here on purpose: tshark needs enough memory to interrupt the
# music on a 1 GB Pi. The analysis script converts the file instead.
echo "Copy it to your workstation (it needs tshark), then run:"
echo "python3 scripts/analyze_target.py ${OUTPUT_PCAP}"
