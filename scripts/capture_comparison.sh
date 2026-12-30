#!/bin/bash
#
# Capture what arrives at the Diretta Host (RAAT or SlimProto) and what leaves
# it for the Target (Diretta), at the same time and on the same clock.
#
# Usage: ./capture_comparison.sh [-s auto|raat|slimproto] [-d seconds]
#
#   -s  Which player to capture. "auto" (default) looks at which program has
#       the ALSA device open, so start the music first.
#   -d  Capture length in seconds (default 60).
#
# Environment overrides: ROON_CORE_IP, LMS_IP

# --- CONFIGURATION ---
ROON_CORE_IP="${ROON_CORE_IP:-172.16.8.8}"
LMS_IP="${LMS_IP:-}"          # empty: read from the player's live connection
SLIMPROTO_PORT=3483           # control channel; the audio itself is HTTP
DURATION=60
SOURCE="auto"

while getopts "s:d:h" opt; do
    case "$opt" in
        s) SOURCE="$OPTARG" ;;
        d) DURATION="$OPTARG" ;;
        *) echo "Usage: $0 [-s auto|raat|slimproto] [-d seconds]"; exit 1 ;;
    esac
done

if ! [[ "$DURATION" =~ ^[1-9][0-9]*$ ]]; then
    echo "❌ Error: duration must be a whole number of seconds."
    exit 1
fi

# 1. Identify Diretta Interface (Output/Target)
#    We assume 'end0' is always the P2P link.
IFACE_TARGET="end0"
if [ ! -d "/sys/class/net/${IFACE_TARGET}" ]; then
    echo "❌ Error: Diretta interface '${IFACE_TARGET}' not found."
    exit 1
fi

# 2. Identify LAN Interface (Input)
#    We find the interface holding the default route to the internet/LAN.
IFACE_LAN=$(ip route | awk '/^default/ {print $5; exit}')
if [ -z "$IFACE_LAN" ]; then
    echo "❌ Error: No default uplink found for LAN traffic."
    exit 1
fi

# 3. Identify the player: the program that holds the ALSA device open.
active_player() {
    local status pid
    for status in /proc/asound/card*/pcm*p/sub*/status; do
        pid=$(awk '/^owner_pid/ {print $3}' "$status" 2>/dev/null)
        [ -n "$pid" ] && tr '\0' ' ' < "/proc/${pid}/cmdline" 2>/dev/null
    done
}

if [ "$SOURCE" = "auto" ]; then
    case "$(active_player)" in
        *squeezelite*) SOURCE="slimproto" ;;
        *RAATServer*)  SOURCE="raat" ;;
        *)
            echo "❌ Error: no known player has the ALSA device open."
            echo "   Start the music first, or name the source with -s."
            exit 1
            ;;
    esac
fi

# 4. Identify the server that feeds that player.
case "$SOURCE" in
    raat)
        SERVER_IP="$ROON_CORE_IP"
        ;;
    slimproto)
        # The control connection stays up for as long as the player is running,
        # so its far end is the server, whichever port the audio comes from.
        if [ -z "$LMS_IP" ]; then
            LMS_IP=$(ss -Htn state established "dport = :${SLIMPROTO_PORT}" |
                awk '{sub(/:[0-9]+$/, "", $4); print $4; exit}')
        fi
        SERVER_IP="$LMS_IP"
        if [ -z "$SERVER_IP" ]; then
            echo "❌ Error: no SlimProto connection found. Is the player running?"
            echo "   You can name the server with LMS_IP=<address>."
            exit 1
        fi
        ;;
    *)
        echo "❌ Error: unknown source '${SOURCE}' (use auto, raat or slimproto)."
        exit 1
        ;;
esac

TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
FILE_INPUT="${SOURCE}_input_${TIMESTAMP}"
FILE_DIRETTA="diretta_output_${TIMESTAMP}"

echo "======================================================="
echo "   Diretta Host: Input vs. Output Traffic Capture"
echo "======================================================="
echo " Source:           ${SOURCE} from ${SERVER_IP}"
echo " LAN Interface:    ${IFACE_LAN} (input)"
echo " Target Interface: ${IFACE_TARGET} (Diretta output)"
echo " Duration:         ${DURATION} seconds"
echo " ALSA stream:      $(awk '/^(format|rate|channels|period_size|buffer_size)/ {printf "%s %s  ", $1, $2}' \
    /proc/asound/card*/pcm*p/sub*/hw_params 2>/dev/null)"
echo "-------------------------------------------------------"

if ! sudo true; then
    echo "❌ Error: this script needs sudo to capture packets."
    exit 1
fi

# Verify dependencies (Audiolinux/Arch and Debian/Ubuntu support)
for cmd in tcpdump tshark; do
    if ! command -v "$cmd" &> /dev/null; then
        echo "Installing $cmd..."
        if command -v pacman &> /dev/null; then
            sudo pacman -Sy --noconfirm --needed wireshark-cli tcpdump
        elif command -v apt-get &> /dev/null; then
            sudo apt-get update && sudo apt-get install -y tshark tcpdump
        else
            echo "Error: package manager not supported. Please install $cmd manually."
            exit 1
        fi
    fi
done

# -s 128: headers only. At 192 kHz a full capture writes 3 MB/s to the card.
# -B 8192: 8 MB kernel buffer, so a burst is not dropped while tcpdump writes.
TCPDUMP_OPTS=(-n -s 128 -B 8192)
if tcpdump -h 2>&1 | grep -q -- '--time-stamp-precision'; then
    TCPDUMP_OPTS+=(--time-stamp-precision=nano)
fi

echo "▶️  Capturing both interfaces for ${DURATION}s. Keep the music playing..."
sudo timeout "${DURATION}" tcpdump -i "${IFACE_LAN}" "${TCPDUMP_OPTS[@]}" \
    -w "${FILE_INPUT}.pcap" "host ${SERVER_IP} and not port 22" &
PID_INPUT=$!
sudo timeout "${DURATION}" tcpdump -i "${IFACE_TARGET}" "${TCPDUMP_OPTS[@]}" \
    -w "${FILE_DIRETTA}.pcap" "not port 22" &
PID_DIRETTA=$!
wait "${PID_INPUT}" "${PID_DIRETTA}"

echo "✅ PCAP files saved. (Check above that 0 packets were dropped by kernel.)"
echo "⚙️  Processing to CSV for analysis..."

# Ensure files are readable by the current user
sudo chmod 644 "${FILE_INPUT}.pcap" "${FILE_DIRETTA}.pcap"

# Both exports carry the absolute time (frame.time_epoch). The two captures
# start a few milliseconds apart, so relative times cannot be compared.
# occurrence=f: one value per field, so no field can add a column.
export_csv() {
    local name="$1"
    shift
    nice tshark -r "${name}.pcap" -T fields \
        -E header=y -E separator=, -E occurrence=f \
        -e frame.time_epoch -e frame.time_relative -e frame.len "$@" \
        > "${name}.csv"
    echo "   -> ${name}.csv created."
}

export_csv "${FILE_INPUT}" -e ip.src -e tcp.srcport -e tcp.dstport \
    -e tcp.seq -e tcp.len -e tcp.window_size \
    -e tcp.analysis.retransmission -e tcp.analysis.zero_window
export_csv "${FILE_DIRETTA}" -e eth.src -e eth.dst -e eth.type -e ip.proto

echo "======================================================="
echo "DONE. Copy both CSV files to your workstation, then run:"
echo "python3 scripts/analyze_comparison.py ${FILE_INPUT}.csv ${FILE_DIRETTA}.csv"
