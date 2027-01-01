#!/bin/bash
#
# Diretta Host QA Check Script v1.32.0
# (Step-granular fixes for stale files + re-run summary for everything else)
#

# --- Colors and Formatting ---
C_RESET=$'\033[0m'
C_RED=$'\033[0;31m'
C_GREEN=$'\033[0;32m'
C_YELLOW=$'\033[1;33m'
C_BLUE=$'\033[0;34m'
C_BOLD=$'\033[1m'

# --- State Variables ---
# Every check belongs to a section of the guide, and every section is safe to
# re-run from the top. header() records which section we are in so that a
# failure can be traced back to the one thing the user has to re-run.
CURRENT_SECTION=""
FAILED_SECTIONS=()

# Some failures do not need their whole section re-run. A check may carry the
# commands from the one step that installs the thing it checks, and a failure
# that has them is reported as those commands instead of as its section. The
# text is the step's own, so the remedy stays what the guide documents; this is
# the same idempotency the sections rely on, at the grain of a step.
TARGETED_FIXES=()

record_fix() {
    TARGETED_FIXES+=("$1"$'\x1f'"$2")
}

record_failure() {
    local where=$1
    [ -z "$where" ] && return
    local seen
    for seen in "${FAILED_SECTIONS[@]}"; do
        [ "$seen" == "$where" ] && return
    done
    FAILED_SECTIONS+=("$where")
}

# A check that cannot be evaluated is not a failure. check_hash returns this
# code when the guide is unreachable, which is normal on a Purist Mode Target
# where DNS is off by design, and says nothing about whether the file is stale.
CHECK_SKIP_CODE=97

# --- Helper Functions ---
check() {
    local rc
    printf "  ${C_BLUE}*${C_RESET} %-68s" "$1"
    eval "$2" &>/dev/null
    rc=$?
    if [ $rc -eq 0 ]; then
        printf '[%sPASS%s]\n' "$C_GREEN" "$C_RESET"
    elif [ $rc -eq $CHECK_SKIP_CODE ]; then
        printf '[%sSKIP%s]\n' "$C_YELLOW" "$C_RESET"
    else
        printf '[%sFAIL%s]\n' "$C_RED" "$C_RESET"
        if [ -n "$3" ]; then
            record_fix "$1" "$3"
        else
            record_failure "$CURRENT_SECTION"
        fi
    fi
}
header() {
    CURRENT_SECTION="$1: ${2#Optional: }"
    echo -e "\n${C_BOLD}${C_YELLOW}--- $1: $2 ---${C_RESET}"
}
print_rerun_summary() {
    if [ ${#FAILED_SECTIONS[@]} -eq 0 ] && [ ${#TARGETED_FIXES[@]} -eq 0 ]; then
        echo -e "\n${C_GREEN}No failures. Nothing to re-run.${C_RESET}"
        return
    fi

    local entry label remedy
    if [ ${#TARGETED_FIXES[@]} -gt 0 ]; then
        echo -e "\n${C_BOLD}${C_YELLOW}--- What to Fix ---${C_RESET}"
        echo -e "  These failures do not need a whole section re-run. Run the"
        echo -e "  commands below, then run this QA check again:"
        for entry in "${TARGETED_FIXES[@]}"; do
            label=${entry%%$'\x1f'*}
            remedy=${entry#*$'\x1f'}
            echo -e "\n    ${C_BLUE}*${C_RESET} ${C_RED}FAILED:${C_RESET} ${C_BOLD}${label}${C_RESET}"
            # The commands print flush left on purpose. A remedy can contain a
            # heredoc, and a heredoc terminator only ends the block when it is
            # alone on its line, so indenting these for looks would leave anyone
            # who pastes the block stuck at a continuation prompt.
            echo
            printf '%s\n' "$remedy"
        done
    fi

    if [ ${#FAILED_SECTIONS[@]} -gt 0 ]; then
        echo -e "\n${C_BOLD}${C_YELLOW}--- What to Re-run ---${C_RESET}"
        echo -e "  Each section below is safe to re-run from the top, and doing so"
        echo -e "  fixes the failures reported above it. Re-run these in order, then"
        echo -e "  run this QA check again:"
        local where
        for where in "${FAILED_SECTIONS[@]}"; do
            echo -e "    ${C_BLUE}*${C_RESET} ${C_BOLD}${where}${C_RESET}"
        done
    fi
}
check_optional_section() {
    if eval "$1" &>/dev/null; then eval "$2"; else echo -e "\n${C_BOLD}${C_YELLOW}--- Skipping QA for $3 (Not Detected) ---\033[0m"; fi
}
check_hash() {
    local file=$1
    local url=$2
    local tmp rc
    [ -f "$file" ] || return 1
    tmp=$(mktemp)
    # A failed download says the guide is unreachable, not that the file is
    # stale, so report it as a skip instead of sending the user to re-run a
    # section that is already correct.
    if ! curl -fsL --max-time 15 -o "$tmp" "$url" || [ ! -s "$tmp" ]; then
        rm -f "$tmp"
        return $CHECK_SKIP_CODE
    fi
    rc=1
    [[ $(md5sum "$file" | awk '{print $1}') == $(md5sum "$tmp" | awk '{print $1}') ]] && rc=0
    rm -f "$tmp"
    return $rc
}

# A git checkout is current when it is missing no commit from its upstream.
#
# Behind is the only failing state. A Host carrying local commits or uncommitted
# edits is someone's work in progress, not a stale copy, and a pull is not the
# remedy for that. Only commits count, so a Host that has been poked at still
# passes as long as it has everything upstream has.
#
# git refuses to run as root in a directory owned by someone else, and fetching
# as root would leave root-owned files behind in .git, so this drops to the
# owner for every git call.
check_repo_current() {
    local dir=$1
    local owner=$2
    local upstream behind
    # Not a checkout at all: nothing to compare, and a pull is not the answer.
    [ -d "$dir/.git" ] || return $CHECK_SKIP_CODE
    # An unreachable remote says the network is down, not that the checkout is
    # stale, so report it as a skip instead of sending the user to git pull.
    sudo -u "$owner" timeout 20 git -C "$dir" fetch -q origin 2>/dev/null || return $CHECK_SKIP_CODE
    upstream=$(sudo -u "$owner" git -C "$dir" rev-parse --abbrev-ref '@{u}' 2>/dev/null) || return $CHECK_SKIP_CODE
    behind=$(sudo -u "$owner" git -C "$dir" rev-list --count "HEAD..$upstream" 2>/dev/null) || return $CHECK_SKIP_CODE
    [ "$behind" -eq 0 ]
}
is_kernel_6_18_or_newer() {
    local kver
    kver=$(uname -r | cut -d'-' -f1)
    local IFS='.'
    local major minor
    read -r major minor _ <<< "$kver"
    major=${major:-0}
    minor=${minor:-0}
    if [ "$major" -gt 6 ] || { [ "$major" -eq 6 ] && [ "$minor" -ge 18 ]; }; then
        return 0
    else
        return 1
    fi
}

# --- State for Optional Checks ---
PYTHON_CHECK_COMPLETE=0

# --- QA Check Functions for Optional Sections ---
run_python_checks() {
    if [[ $PYTHON_CHECK_COMPLETE -eq 0 ]]; then
        header 'Appendices 2 & 4' 'Optional: Python Environment'
        check 'pyenv is installed for user audiolinux' '[ -d /home/audiolinux/.pyenv ]'
        check 'A python version is installed via pyenv' 'ls /home/audiolinux/.pyenv/versions | grep -q "[0-9]"'
        check '.bashrc is configured for pyenv' 'grep -q "pyenv init" /home/audiolinux/.bashrc'
        PYTHON_CHECK_COMPLETE=1
    fi
}
run_appendix1_checks() {
    header "Appendix 1" "Optional: Argon ONE Fan Control"
    check "/boot/config.txt enables i2c" "grep -q '^dtparam=i2c_arm=on' /boot/config.txt"
    check "i2c udev rule exists" "[ -f /etc/udev/rules.d/99-i2c.rules ]"
    check "'argonone-c-git' package is installed" "pacman -Q argonone-c-git"
    check "'argononed' service is enabled" "systemctl is-enabled argononed.service"
    check "'argononed' service is active" "systemctl is-active argononed.service"
    check "Software mode override uses 'active wait' loop" "grep -q 'while.*i2c-1' /etc/systemd/system/argononed.service.d/software-mode.conf"
    check "Late-start override file exists" "[ -f /etc/systemd/system/argononed.service.d/override.conf ]"
    check "Late-start override is set for 'multi-user.target'" "grep -q 'After=multi-user.target' /etc/systemd/system/argononed.service.d/override.conf"
    check "Custom fan schedule '/etc/argononed.conf' exists" "[ -f /etc/argononed.conf ]"
}
run_appendix2_checks() {
    check_optional_section "[ -d /home/audiolinux/.pyenv ]" "run_python_checks" "Python Environment"
    header "Appendix 2" "Optional: IR Remote Control"
    check "'audiolinux' user is in 'input' group" "groups audiolinux | grep -q '\<input\>'"
    check "'roon-ir-remote' directory exists" "[ -d /home/audiolinux/roon-ir-remote ]"

    # The remote is a git clone, updated by Step 3. A Host left on an older
    # commit passes every other check here - enabled, active, correctly wired -
    # while running code that, for instance, exits the service on a remote
    # button the config does not map. Nothing else in this section would say so,
    # and a file hash would not either: an update spans the whole repo.
    check "'roon-ir-remote' repo is up-to-date" \
        "check_repo_current /home/audiolinux/roon-ir-remote audiolinux" \
        "cd ~/roon-ir-remote && git pull
sudo systemctl restart roon-ir-remote.service"
    check "Roon IR config 'app_info.json' exists" "[ -f /home/audiolinux/roon-ir-remote/app_info.json ]"

    # Without a receiver the unit skips itself, so a Host where someone has
    # disabled it is just as correct as one where it is still enabled.
    local ir_receiver=
    grep -iqE "flirc|gpio_ir_recv" /proc/bus/input/devices 2>/dev/null && ir_receiver=1
    if [ -n "$ir_receiver" ]; then
        check "'roon-ir-remote' service is enabled" "systemctl is-enabled roon-ir-remote.service"
    else
        echo -e "  ${C_YELLOW}* Skipping enabled check: Flirc or Argon IR receiver not detected.${C_RESET}"
    fi

    # The unit follows roonbridge.service: skipped when Roon Bridge was never
    # installed, skipped when it is installed but stopped, and stopped and
    # restarted along with it. A Host missing these lines is running a
    # pre-dependency copy of Appendix 2, Step 6.
    local ir_unit="/etc/systemd/system/roon-ir-remote.service"
    check "IR unit skips itself without Roon Bridge" \
        "grep -q '^ConditionPathExists=/opt/RoonBridge/VERSION' $ir_unit"
    check "IR unit stops with Roon Bridge" "grep -q '^PartOf=roonbridge.service' $ir_unit"
    check "IR unit starts after Roon Bridge" "grep -q '^After=.*roonbridge.service' $ir_unit"
    check "IR unit skips itself when Roon Bridge is stopped" \
        "grep -q '^ExecCondition=.*is-active --quiet roonbridge.service' $ir_unit"
    # Without this the drop-in below starts the remote on a Host with no IR
    # receiver, even when it is disabled, and it crash-loops every 6 seconds.
    check "IR unit skips itself without an IR receiver" \
        "grep -q '^ExecCondition=.*gpio_ir_recv.*/proc/bus/input/devices' $ir_unit" \
        "sudo sed -i -e '/^ExecCondition=.*gpio_ir_recv/d' -e '/^ExecStart=/i ExecCondition=/usr/bin/grep -qE \"flirc Keyboard|gpio_ir_recv\" /proc/bus/input/devices' $ir_unit
sudo systemctl daemon-reload
sudo systemctl restart roon-ir-remote.service"
    check "Roon Bridge drop-in pulls in the IR remote" \
        "grep -q '^Wants=roon-ir-remote.service' /etc/systemd/system/roonbridge.service.d/10-roon-ir-remote.conf"

    # Hardware and Roon Bridge gates for the active service check. The unit is
    # bound to roonbridge.service, so it is deliberately inactive on a Host that
    # runs HQPlayer NAA, UPnP or another non-Roon protocol.
    if ! [ -f /opt/RoonBridge/VERSION ]; then
        echo -e "  ${C_YELLOW}* Skipping active check: Roon Bridge is not installed.${C_RESET}"
    elif [ -n "$ir_receiver" ]; then
        check "'roon-ir-remote' service is active" "systemctl is-active roon-ir-remote.service"
    else
        echo -e "  ${C_YELLOW}* Skipping active check: Flirc or Argon IR receiver not detected.${C_RESET}"
    fi

    check "'set-roon-zone' script is up-to-date" "check_hash /usr/local/bin/set-roon-zone https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/set-roon-zone" \
        "curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/set-roon-zone
sudo install -m 0755 set-roon-zone /usr/local/bin/
rm set-roon-zone"

    # Only check for Argon IR specifics if the dtoverlay is active in /boot/config.txt
    if grep -q '^dtoverlay=gpio-ir,gpio_pin=23' /boot/config.txt; then
        header "Appendix 2b" "Optional: Argon IR Receiver"
        check "/boot/config.txt enables Argon IR" "grep -q '^dtoverlay=gpio-ir,gpio_pin=23' /boot/config.txt"
        check "Argon IR keymap '/etc/rc_keymaps/argon.toml' exists" "[ -f /etc/rc_keymaps/argon.toml ]"
        check "'ir-keymap' service is enabled" "systemctl is-enabled ir-keymap.service"
    fi
}
run_appendix4_checks() {
    check_optional_section "[ -d /home/audiolinux/.pyenv ]" "run_python_checks" "Python Environment"
    header "Appendix 4" "Optional: Purist Mode Web UI"
    check "'avahi-daemon' service is enabled" "systemctl is-enabled avahi-daemon.service"
    check "Avahi is configured for USB LAN" "[ -f /etc/avahi/avahi-daemon.conf.d/interface-scoping.conf ]"
    check "Avahi restarts if it dies" "systemctl show avahi-daemon.service -p Restart --value | grep -q '^always$'" \
        "sudo mkdir -p /etc/systemd/system/avahi-daemon.service.d
cat <<EOT | sudo tee /etc/systemd/system/avahi-daemon.service.d/restart.conf
[Unit]
StartLimitIntervalSec=0

[Service]
Restart=always
RestartSec=2
EOT
sudo systemctl daemon-reload"
    check "Web UI SSH key exists" "[ -f /home/audiolinux/.ssh/purist_app_key ]"
    check "Web UI app file is up-to-date" "check_hash /home/audiolinux/purist-mode-webui/app.py https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/purist-mode-webui.py" \
        "curl -L https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/purist-mode-webui.py -o /home/audiolinux/purist-mode-webui/app.py
sudo systemctl restart purist-webui.service"
    check "Python has port binding capability" "getcap \$(readlink -f /home/audiolinux/.pyenv/versions/purist-webui/bin/python) | grep -q 'cap_net_bind_service.ep'" \
        "sudo pacman -S --noconfirm --needed libcap
PYTHON_EXEC=\$(readlink -f /home/audiolinux/.pyenv/versions/purist-webui/bin/python)
sudo setcap 'cap_net_bind_service=+ep' \"\$PYTHON_EXEC\""
    check "Web UI sudoers file exists" "[ -f /etc/sudoers.d/webui-restarts ]"
    check "'pm-power' script exists" "[ -x /usr/local/bin/pm-power ]"
    check "Web UI sudoers allows 'pm-power'" "grep -q 'NOPASSWD: /usr/local/bin/pm-power' /etc/sudoers.d/webui-restarts"
    check "'purist-webui' service is enabled" "systemctl is-enabled purist-webui.service"
    check "'purist-webui' service is active" "systemctl is-active purist-webui.service"
}
run_appendix6_checks() {
    header "Appendix 6" "Optional: Realtime Performance Tuning"
    check "Kernel configured for isolation (nohz_full)" "grep -q 'nohz_full=2,3' /boot/cmdline.txt"
    check "AudioLinux isolation config exists" "grep -q 'ISOLATED1=\"2,3\"' /opt/configuration/isolated.conf"

    # Old rtapp.timer must be disabled
    check "'rtapp.timer' service is disabled" "! systemctl is-enabled rtapp.timer" \
        "sudo systemctl stop rtapp.timer
sudo systemctl disable rtapp.timer"

    # Disabling the timer does not undo what it already did. Enabling an audio
    # service from the AudioLinux menu starts it, one run raises syncAlsa to
    # FIFO 80, and the process keeps that until it restarts, so the check above
    # can pass while Diretta still outranks end0's IRQ thread (FIFO 50, the
    # kernel default). Seen on office 2026-12-29. Only checked where Critical
    # Priority is meant to be off, as in Appendix 7.
    if is_kernel_6_18_or_newer; then
        check "Diretta's live priority is below the network port's (50)" \
            "ps -eLo cls,rtprio,comm | awk '\$3 == \"syncAlsa\" {n++; if ((\$1 == \"FF\" || \$1 == \"RR\") && \$2 >= 50) bad=1} END {exit (bad || !n)}'" \
            "sudo systemctl daemon-reload
sudo systemctl restart diretta_alsa"
    fi

    # Check Diretta Isolation
    DPID=$(systemctl show --property MainPID --value diretta_alsa.service 2>/dev/null)
    if [[ -n "$DPID" && "$DPID" -ne 0 ]]; then
        check "Diretta service (PID $DPID) is on isolated cores (2, 3, or 2-3)" "taskset -cp $DPID | awk -F': ' '{print \$2}' | grep -q -E '2,3|2-3|3|2'"
        if ! taskset -cp "$DPID" 2>/dev/null | awk -F': ' '{print $2}' | grep -q -E '2,3|2-3|3|2'; then
             ACTUAL=$(taskset -cp "$DPID" 2>/dev/null | awk -F': ' '{print $2}')
             echo -e "      ${C_YELLOW}-> Diagnostic: Actual affinity is: ${ACTUAL:-unknown}${C_RESET}"
        fi
    else
        check "Diretta service is running" "false"
    fi

    # Check RoonBridge Isolation (only if installed)
    if pacman -Q roonbridge &>/dev/null; then
        RPID=$(systemctl show --property MainPID --value roonbridge.service 2>/dev/null)
        if [[ -n "$RPID" && "$RPID" -ne 0 ]]; then
            check "RoonBridge (PID $RPID) is NOT on isolated cores (2 or 3)" "taskset -cp $RPID | awk -F': ' '\$2 ~ /[23]/ {exit 1}'"
            if taskset -cp "$RPID" 2>/dev/null | awk -F': ' '{print $2}' | grep -q '[23]'; then
                 ACTUAL=$(taskset -cp "$RPID" 2>/dev/null | awk -F': ' '{print $2}')
                 echo -e "      ${C_YELLOW}-> Diagnostic: Actual affinity is: ${ACTUAL:-unknown}${C_RESET}"
            fi
        else
            check "RoonBridge service is running" "false"
        fi
    fi

    check "Network IRQs (end0) are pinned to cores 2-3 (affinity 'c')" "(for irq in \$(grep 'end0' /proc/interrupts | awk '{print \$1}' | tr -d :); do grep -q 'c$' /proc/irq/\$irq/smp_affinity || exit 1; done)"
    check "Uplink IRQs (enu/enp) are NOT on isolated cores" "(for irq in \$(grep -E 'enu|enp' /proc/interrupts | awk '{print \$1}' | tr -d :); do grep -v -q 'c$' /proc/irq/\$irq/smp_affinity || exit 1; done)"
}
run_appendix7_checks() {
    header "Appendix 7" "Optional: Diretta Configuration Tuning"
    CONFIG="/opt/diretta-alsa/setting.inf"
    check "Diretta 'CpuSend' pinned to Core 2" "grep -q '^CpuSend=2' $CONFIG"
    check "Diretta 'CpuOther' pinned to Core 3" "grep -q '^CpuOther=3' $CONFIG"
    check "Diretta 'CPUFLOW' optimization enabled" "grep -q '^CPUFLOW=3' $CONFIG"
    check "Diretta 'ScanOnlineStop' is enabled" "grep -q '^ScanOnlineStop=enable' $CONFIG"
    if is_kernel_6_18_or_newer; then
        check "ThredMode bitmask activates Core Pinning (no Critical Priority)" "perl -F= -ane 'if(/^ThredMode=/){\$f=1; exit((int(\$F[1])&0x11)==0x10?0:1)} END{exit 1 if !\$f}' $CONFIG"
    else
        check "ThredMode bitmask activates Core Pinning" "perl -F= -ane 'if(/^ThredMode=/){\$f=1; exit((int(\$F[1])&0x10)==0x10?0:1)} END{exit 1 if !\$f}' $CONFIG"
    fi
}
run_appendix8_checks() {
    header "Appendix 8" "Optional: Purist 100Mbps Network Mode"
    check "'limit-speed-100m' service is enabled" "systemctl is-enabled limit-speed-100m.service"
    check "'limit-speed-100m' service is active" "systemctl is-active limit-speed-100m.service"
    check "Link speed is optimized (10Mb/s or 100Mb/s)" "ethtool end0 | grep -qEe 'Speed: (10|100)Mb/s'"
    check "Duplex is Full" "ethtool end0 | grep -q 'Duplex: Full'"
    # The flag and the negotiated speed are the two halves of Super Purist, and
    # limit-speed-100m.service sets the link from the flag alone at boot. A
    # lasting disagreement means a Super Purist session was interrupted, so the
    # link and the Diretta profile no longer describe the same mode.
    if [ -f /home/audiolinux/purist-mode-webui/super_purist.flag ]; then
        check "Super Purist flag agrees with the 10Mb/s link" "ethtool end0 | grep -q 'Speed: 10Mb/s'"
    else
        check "Cleared Super Purist flag agrees with the 100Mb/s link" "ethtool end0 | grep -q 'Speed: 100Mb/s'"
    fi
    if is_kernel_6_18_or_newer; then
        check "'disable-eee' service is enabled" "systemctl is-enabled disable-eee.service"
        check "'disable-eee' service is active" "systemctl is-active disable-eee.service"
        check "Energy Efficient Ethernet (EEE) is disabled" "ethtool --show-eee end0 | grep -q 'EEE status: disabled'"
    fi
}
run_appendix9_checks() {
    header "Appendix 9" "Optional: Jumbo Frames Optimization"
    CURRENT_MTU=$(ip link show end0 | grep -o 'mtu [0-9]*' | awk '{print $2}')
    # 1500 is the floor of the ladder, reached by changing nothing. Appendix 9
    # is optional, so a stock link is a valid outcome and not a failure -- but
    # every jumbo assertion below would be meaningless, so stop here.
    if [ "$CURRENT_MTU" -eq 1500 ]; then
        check "Appendix 9 not applied (MTU 1500, optional)" "true"
        return
    fi
    if ip link show end0 | grep -qE 'mtu (2032|3824|9000|10222)'; then
        check "Interface end0 configured for Jumbo (MTU $CURRENT_MTU)" "true"
    else
        check "Interface end0 configured for Jumbo (MTU 2032, 3824, 9000 or 10222)" "false"
        return
    fi
    if grep -qE '^MTUBytes=(2032|3824|9000|10222)' /etc/systemd/network/end0.network; then
        check "Systemd network config contains MTUBytes setting" "true"
    else
        check "Systemd network config contains MTUBytes setting" "false"
    fi

    if [ "$CURRENT_MTU" -eq 10222 ]; then
        check "Link carries a 10194-byte frame (MTU 10222)" "ping -c 1 -w 1 -M do -s 10194 diretta-target"
    elif [ "$CURRENT_MTU" -eq 9000 ]; then
        check "Link carries a 8972-byte frame (MTU 9000)" "ping -c 1 -w 1 -M do -s 8972 diretta-target"
    elif [ "$CURRENT_MTU" -eq 3824 ]; then
        check "Link carries a 3796-byte frame (MTU 3824)" "ping -c 1 -w 1 -M do -s 3796 diretta-target"
    elif [ "$CURRENT_MTU" -eq 2032 ]; then
        check "Link carries a 2004-byte frame (MTU 2032)" "ping -c 1 -w 1 -M do -s 2004 diretta-target"
    fi

    CONFIG="/opt/diretta-alsa/setting.inf"
    # Every CycleTime assertion below is meaningless unless the Host uses its
    # own profile: at any non-zero TargetProfileLimitTime, Diretta's automatic
    # target profile elects the cycle and CycleTime never reaches the wire.
    check "TargetProfileLimitTime is 0" "grep -q '^TargetProfileLimitTime=0' $CONFIG"
    # FlexCycle steers the send timing to track the Target's clock; disabled,
    # the cycle holds a fixed grid and drift is absorbed in the frame size.
    # Measured 2026-09-30 at every tier below: never worse, and up to 10x less
    # jitter at the longer cycles. The fix reloads units before restarting:
    # AudioLinux's own menus rewrite diretta_alsa.service, and a restart
    # without the reload keeps running the previously loaded definition.
    check "FlexCycle is disabled" "grep -q '^FlexCycle=disable' $CONFIG" \
        "sudo sed -i 's/^FlexCycle=.*/FlexCycle=disable/' /opt/diretta-alsa/setting.inf
sudo systemctl daemon-reload
sudo systemctl restart diretta_alsa"
    if [ -f "$CONFIG" ]; then
        CT=$(grep '^CycleTime=' "$CONFIG" | cut -d= -f2)
        IC=$(grep '^InfoCycle=' "$CONFIG" | cut -d= -f2)
        if [[ -n "$CT" && -n "$IC" ]]; then
            check "InfoCycle ($IC) is 100x CycleTime ($CT)" "[[ $((CT * 100)) -eq $IC ]]"
        fi
    fi
    # Super Purist is the flag PLUS the enforced 10 Mbps link, matching
    # get_current_system_state() in purist-mode-webui.py. A stale flag alone
    # must not be read as Super Purist, or this asserts the wrong CycleTime.
    if [ -f /home/audiolinux/purist-mode-webui/super_purist.flag ] \
        && ethtool end0 2>/dev/null | grep -q 'Speed: 10Mb/s'; then
        check "CycleTime is optimized (1800us for Super Purist)" "grep -q '^CycleTime=1800' $CONFIG"
    elif [ "$CURRENT_MTU" -eq 10222 ]; then
        # 10222 keeps the 1500us cycle: it exists to fit 32-bit/768 kHz into one
        # transmission per cycle (6.144 B/us x 1500 = 9216 + 2 = 9218 bytes), not
        # to lengthen the cycle further.
        check "CycleTime is optimized (1500us for MTU 10222)" "grep -q '^CycleTime=1500' $CONFIG"
    elif [ "$CURRENT_MTU" -eq 9000 ]; then
        check "CycleTime is optimized (1500us for MTU 9000)" "grep -q '^CycleTime=1500' $CONFIG"
    elif [ "$CURRENT_MTU" -eq 3824 ]; then
        check "CycleTime is optimized (1300us for MTU 3824)" "grep -q '^CycleTime=1300' $CONFIG"
    elif [ "$CURRENT_MTU" -eq 2032 ]; then
        # 696, not 700: with FlexCycle disabled, DXD needs 3% headroom in the
        # frame, and at 700us it is split across two.
        check "CycleTime is optimized (696us for MTU 2032)" "grep -q '^CycleTime=696' $CONFIG" \
            "sudo sed -i 's/^CycleTime=.*/CycleTime=696/' /opt/diretta-alsa/setting.inf
sudo sed -i 's/^InfoCycle=.*/InfoCycle=69600/' /opt/diretta-alsa/setting.inf
sudo systemctl daemon-reload
sudo systemctl restart diretta_alsa"
    else
        check "CycleTime is optimized" "false"
    fi
}
run_step9_checks() {
    header "Step 9" "Optional: Roon Integration"
    check "'roonbridge' is installed" "pacman -Q roonbridge"
    check "'roonbridge' service is enabled" "systemctl is-enabled roonbridge.service"
    check "'roonbridge' service is active" "systemctl is-active roonbridge.service"
}
run_step10_checks() {
    header "Step 10" "Optional: UPnP Integration"
    check "'mpd' package is installed" "pacman -Q mpd"
    check "'upmpdcli' package is installed" "pacman -Q upmpdcli"
    check "'mpd' service is enabled" "systemctl is-enabled mpd.service"
    check "'mpd' service is active" "systemctl is-active mpd.service"
    check "'upmpdcli' service is enabled" "systemctl is-enabled upmpdcli.service"
    check "'upmpdcli' service is active" "systemctl is-active upmpdcli.service"
    check "MPD ALSA output device is configured for Diretta ('hw:0,0')" "grep -q 'device \"hw:0,0\"' /etc/mpd.conf"
    check "UPMPDCLI avfriendlyname is set to 'Diretta'" "grep -iq '^avfriendlyname = Diretta' /etc/upmpdcli.conf"
    check "UPMPDCLI friendlyname is configured" "grep -q '^friendlyname = ' /etc/upmpdcli.conf"
    check "UPMPDCLI network interface is configured" "grep -q '^upnpiface = ' /etc/upmpdcli.conf"
}

# Squeezelite exits when the Diretta card does not exist yet, which happens on
# some boots because diretta_alsa.service counts as started before its card
# appears. Without a restart policy the player then stays off until someone
# starts it by hand. Seen on office 2026-12-28 and 2027-01-01.
run_step12_checks() {
    header "Step 12" "Optional: LMS Integration"
    check "'squeezelite' is installed" "pacman -Q squeezelite || pacman -Q squeezelite-git"
    # start, not restart: it brings back a player that has already given up and
    # leaves one that is playing alone.
    check "Squeezelite restarts if the Diretta card is not ready" \
        "systemctl show squeezelite.service -p Restart --value | grep -qE '^(on-failure|always)$'" \
        "sudo mkdir -p /etc/systemd/system/squeezelite.service.d
cat <<'EOT' | sudo tee /etc/systemd/system/squeezelite.service.d/restart.conf
[Unit]
After=diretta_alsa.service
StartLimitIntervalSec=0

[Service]
Restart=on-failure
RestartSec=3
EOT
sudo systemctl daemon-reload
sudo systemctl start squeezelite.service"
    check "'squeezelite' service is active" "systemctl is-active squeezelite.service" \
        "sudo systemctl start squeezelite.service
systemctl status squeezelite.service --no-pager"
    check "Squeezelite plays to the Diretta card ('hw:0,0')" "grep -q '^AUDIO_DEV=\"-o hw:0,0\"' /etc/squeezelite.conf"
}

# --- Main Script ---
if [ "$EUID" -ne 0 ]; then echo -e "${C_RED}Please run this script with sudo or as root.${C_RESET}"; exit 1; fi
echo -e "${C_BOLD}Starting Diretta Host Configuration Quality Assurance Check...${C_RESET}"

header "Section 3" "Core System Configuration"
check "/etc/machine-id is not empty" "[ -s /etc/machine-id ]"

header "Section 4" "System Updates & Time"
check "'chrony' package is installed" "pacman -Q chrony"
check "'chronyd' service is enabled" "systemctl is-enabled chronyd.service"
check "'chronyd' service is active" "systemctl is-active chronyd.service"
check "Timezone is configured" "[ -e /etc/localtime ] && [[ \$(readlink /etc/localtime) == ../usr/share/zoneinfo/* ]]"
check "'dnsutils' package is installed (for menu updates)" "pacman -Q dnsutils"

header "Section 5" "Point-to-Point Network Configuration"
check "P2P network file 'end0.network' exists" "[ -f /etc/systemd/network/end0.network ]"
check "P2P network file contains correct IP" "grep -q 'Address=172.20.0.1/24' /etc/systemd/network/end0.network"
check "USB LAN network file 'usb-uplink.network' exists" "[ -f /etc/systemd/network/usb-uplink.network ]"
check "USB LAN network file is set for DHCP" "grep -q 'DHCP=yes' /etc/systemd/network/usb-uplink.network"
check "No Jumbo Frames on Uplink" "[[ -z \$(ip link show | awk -F'[: ]+' '\$1 ~ /^[0-9]+/ && \$2 !~ /^lo|^end|^wl/ && \$5 > 1500 {print \$5}') ]]"

check "Generic network file 'enp.network' is removed" "! [ -f /etc/systemd/network/enp.network ]"
check "Generic network file 'en.network' is removed" "! [ -f /etc/systemd/network/en.network ]"
check "Generic network file 'auto.network' is removed" "! [ -f /etc/systemd/network/auto.network ]"
check "Generic network file 'eth.network' is removed" "! [ -f /etc/systemd/network/eth.network ]"

check "/etc/hosts contains 'diretta-target' entry" "grep -q '172.20.0.2.*diretta-target' /etc/hosts"
check "IP forwarding is enabled in sysctl.d" "grep -q 'net.ipv4.ip_forward=1' /etc/sysctl.d/99-ip-forwarding.conf"
check "IP forwarding is active in kernel" "[[ \$(cat /proc/sys/net/ipv4/ip_forward) -eq 1 ]]"
check "'nftables' package is installed" "pacman -Q nftables"
check "'nftables' service is enabled" "systemctl is-enabled nftables.service"
check "'nftables' service has not failed" "! systemctl is-failed --quiet nftables.service"
check "nftables config file '/etc/nftables.conf' exists" "[ -f /etc/nftables.conf ]"
check "nftables config contains DNAT rule (5101 -> 5001)" "grep -q 'tcp dport 5101 dnat to 172.20.0.2:5001' /etc/nftables.conf"
check "nftables config contains FORWARD rule (-> 5001)" "grep -q 'ip daddr 172.20.0.2 tcp dport 5001 ct state new accept' /etc/nftables.conf"

check "nftables MASQUERADE rule exists (enp*)" "grep -q 'oifname \"enp\*\" masquerade' /etc/nftables.conf"
check "nftables MASQUERADE rule exists (enu*)" "grep -q 'oifname \"enu\*\" masquerade' /etc/nftables.conf"
check "nftables MASQUERADE rule exists (wlp*)" "grep -q 'oifname \"wlp\*\" masquerade' /etc/nftables.conf"

check "Old 'iptables' service is disabled" "! systemctl is-enabled iptables.service 2>/dev/null"
check "Old 'iptables' rule file is removed" "! [ -f /etc/iptables/iptables.rules ] 2>/dev/null"
check "USB Ethernet udev rule exists" "[ -f /etc/udev/rules.d/99-ax88179a.rules ]"
check "'uplink-link-check' script is up-to-date" "check_hash /usr/local/bin/uplink-link-check https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/uplink-link-check" \
        "curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/uplink-link-check
sudo install -m 0755 uplink-link-check /usr/local/bin/
rm uplink-link-check"
check "'uplink-link-check' service is enabled" "systemctl is-enabled uplink-link-check.service" \
        "cat <<'EOT' | sudo tee /etc/systemd/system/uplink-link-check.service
[Unit]
Description=Restart USB Ethernet negotiation if the uplink has no link
After=systemd-networkd.service

[Service]
Type=exec
ExecStart=/usr/local/bin/uplink-link-check

[Install]
WantedBy=multi-user.target
EOT
sudo systemctl daemon-reload
sudo systemctl enable uplink-link-check.service"
check "MOTD update script is up-to-date" "check_hash /opt/scripts/update/update_motd.sh https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/update_motd.sh" \
        "[ -f /opt/scripts/update/update_motd.sh.dist ] || sudo mv /opt/scripts/update/update_motd.sh /opt/scripts/update/update_motd.sh.dist
curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/update_motd.sh
sudo install -m 0755 update_motd.sh /opt/scripts/update/
rm update_motd.sh"

header "Section 7" "Common System Optimizations"

# 7.1. Fix Systemd "Degraded" State
check "'shadow' service is not in a failed state" "! systemctl is-failed --quiet shadow.service"

# 7.2. Correct sudoers Rule Precedence
check "sudoers rule order is correct" "awk '/^audiolinux ALL=\\(ALL\\) ALL$/ {u=NR} /^@includedir/ {i=NR} END {exit !(u && i && u < i)}' /etc/sudoers" \
    "curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/fix-sudoers-order.sh | sudo bash"

# 7.3. Optimize Boot Time
check "'wait-online' service is disabled (for fast boot)" "! systemctl is-enabled systemd-networkd-wait-online.service"
check "MOTD wait-for-ip drop-in exists" "[ -f /etc/systemd/system/update_motd.service.d/wait-for-ip.conf ]"
check "MOTD service actively waits for a default route" "grep -q 'while.*ip route' /etc/systemd/system/update_motd.service.d/wait-for-ip.conf"

# 7.4. Create the Repair Script
check "Boot repair script is up-to-date" "check_hash /usr/local/sbin/check-and-repair-boot.sh https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/check-and-repair-boot.sh" \
        "curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/check-and-repair-boot.sh
sudo install -m 0755 check-and-repair-boot.sh /usr/local/sbin/
rm check-and-repair-boot.sh"

# 7.5. Create the systemd Service File
check "'boot-repair' service file exists" "[ -f /etc/systemd/system/boot-repair.service ]"
check "'boot-repair' service is enabled" "systemctl is-enabled boot-repair.service"

# 7.6. Minimize Disk I/O
check "Journald is set to volatile storage" "grep -q '^Storage=volatile' /etc/systemd/journald.conf"

header "Section 8" "Diretta Software & System Logging"
check "'diretta-alsa-daemon' package is installed" "pacman -Q diretta-alsa-daemon"
check "'diretta-alsa-dkms' package is installed" "pacman -Q diretta-alsa-dkms"
check "'diretta_alsa' service is enabled" "systemctl is-enabled diretta_alsa.service"
check "'diretta_alsa' service is active" "systemctl is-active diretta_alsa.service"
check "Diretta is configured for 'end0' interface" "grep -q 'Interface=end0' /opt/diretta-alsa/setting.inf"
check "Diretta 'ScanOnlineStop' is enabled" "grep -q '^ScanOnlineStop=enable' /opt/diretta-alsa/setting.inf"
check "Diretta service is set to auto-restart" "[ -f /etc/systemd/system/diretta_alsa.service.d/restart.conf ] && grep -q 'Restart=on-failure' /etc/systemd/system/diretta_alsa.service.d/restart.conf"

header "Section 8a" "Diretta Compiler Toolchain"
K_VER=$(grep -oP 'clang version \K[0-9]+' /proc/version)
LATEST_LLVM=$(pacman -Ss '^llvm[0-9]+$' | grep -oP '^extra/llvm\K[0-9]+' | sort -nr | head -n 1)

if [[ -n "$K_VER" && "$K_VER" -le "$LATEST_LLVM" ]]; then
    check "Compiler profile script exists (Required for LLVM $K_VER)" "[ -f /etc/profile.d/llvm_diretta.sh ]"
    check "Compiler profile script sets PATH" "grep -q 'export PATH=.*bin:\$PATH' /etc/profile.d/llvm_diretta.sh"
else
    check "System default toolchain prioritized (No profile script needed)" "! [ -f /etc/profile.d/llvm_diretta.sh ]"
    check "Clang version matches kernel ($K_VER)" "clang --version | grep -q 'clang version $K_VER'"
fi

check "pacman.conf ignores 'clang'" "grep -Pq '^IgnorePkg\s*=\s*.*(clang|clang[0-9]+)' /etc/pacman.conf"
check "pacman.conf ignores 'llvm'" "grep -Pq '^IgnorePkg\s*=\s*.*(llvm|llvm[0-9]+)' /etc/pacman.conf"
check "pacman.conf ignores 'lld'" "grep -Pq '^IgnorePkg\s*=\s*.*(lld|lld[0-9]+)' /etc/pacman.conf"
check "pacman.conf ignores 'diretta-alsa-daemon'" "grep -Pq '^IgnorePkg\s*=\s*.*diretta-alsa-daemon' /etc/pacman.conf"
check "pacman.conf ignores 'diretta-alsa-dkms'" "grep -Pq '^IgnorePkg\s*=\s*.*diretta-alsa-dkms' /etc/pacman.conf"

# --- Optional Step & Appendix Checks ---
check_optional_section "pacman -Q roonbridge" "run_step9_checks" "Step 9 (Roon Integration)"
check_optional_section "systemctl is-enabled upmpdcli.service 2>/dev/null" "run_step10_checks" "Step 10 (UPnP Integration)"
check_optional_section "systemctl is-enabled squeezelite.service" "run_step12_checks" "Step 12 (LMS Integration)"
check_optional_section "pacman -Q argonone-c-git" "run_appendix1_checks" "Appendix 1 (Argon ONE Fan)"
check_optional_section "[ -d /home/audiolinux/roon-ir-remote ]" "run_appendix2_checks" "Appendix 2 (IR Remote)"
check_optional_section "[ -d /home/audiolinux/purist-mode-webui ]" "run_appendix4_checks" "Appendix 4 (Web UI)"
check_optional_section "grep -q 'ISOLATED1=\"2,3\"' /opt/configuration/isolated.conf 2>/dev/null" "run_appendix6_checks" "Appendix 6 (Realtime Tuning)"
check_optional_section "grep -q '^CpuSend=[0-9]' /opt/diretta-alsa/setting.inf 2>/dev/null" "run_appendix7_checks" "Appendix 7 (Diretta Tuning)"
check_optional_section "systemctl is-enabled limit-speed-100m.service" "run_appendix8_checks" "Appendix 8 (100Mbps Mode)"
check_optional_section "grep -qE '^MTUBytes=(2032|3824|9000|10222)$' /etc/systemd/network/end0.network 2>/dev/null" "run_appendix9_checks" "Appendix 9 (Jumbo Frames)"

print_rerun_summary

echo -e "\n${C_BOLD}QA Check Complete.${C_RESET}"

echo ""

# Exit non-zero when anything failed, so a caller can gate on it: prepare_system
# refuses to pack a card whose QA did not pass, because a fault baked into an
# image ships to everyone who flashes it and the remedy is another reflash.
# check() is the only writer of both arrays and records a failure into exactly
# one of them -- TARGETED_FIXES when it carries its own remedy, FAILED_SECTIONS
# otherwise -- so their combined length is the failure count. A SKIP is not a
# failure, and check_status() never records at all, which is why an unlicensed
# Target still packs.
if [ ${#FAILED_SECTIONS[@]} -gt 0 ] || [ ${#TARGETED_FIXES[@]} -gt 0 ]; then
    exit 1
fi
exit 0
