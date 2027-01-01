# Building a Dedicated Diretta Link with AudioLinux on Raspberry Pi

This guide provides comprehensive, step-by-step instructions for configuring two Raspberry Pi devices as a dedicated Diretta Host and Diretta Target. This setup uses a direct, point-to-point Ethernet connection between the two devices for the ultimate in network isolation and audio performance.

The **Diretta Host** will connect to your main network (to access your music server) and will also act as a gateway for the Target. The **Diretta Target** will connect only to the Host and your USB DAC or DDC.

## Managing Versions

I aim to keep this guide compatible with the current official AudioLinux download link provided by Piero.

**Current Validation:**
These instructions were last tested with **AudioLinux V5** (Image: `audiolinux_pi4-pi5_550`, Menu Version: `561`).

**A Note on Updates:**
Because AudioLinux is based on Arch (a rolling release), a fresh install will always pull the absolute latest software. Once your system is singing, you have two choices:

1.  **Update Frequently:** Commit to updating at least monthly so you can fix small breakages as they happen.
2.  **Lock It Down (Recommended):** If it sounds great, don't fix it. Create a backup image and enjoy the music!

## An Introduction to the Reference Roon Architecture

Welcome to the definitive guide for building a state-of-the-art Roon streaming endpoint. While AudioLinux supports other protocols, I will use Roon as the example for this build. You may use the menu system on the Diretta Host to install support for other protocols, including HQPlayer, Audirvana, DLNA, AirPlay, etc. Before diving into the step-by-step instructions, it's important to understand the "why" behind this project. This introduction will explain the problem this architecture solves, why it's fundamentally superior to many high-cost commercial alternatives, and how this DIY project represents a direct and rewarding path to unlocking the ultimate sound quality from your Roon system.

### The Roon Paradox: A Powerful Experience with a Sonic Caveat

Roon is celebrated, almost universally, as the most powerful and engaging music management system available. Its rich metadata and seamless user experience are second to none. However, this functional supremacy has long been dogged by a persistent critique from a vocal segment of the audiophile community: that Roon's sound quality can be compromised, often described as "flat, dull, and lifeless" compared to other players.

This "Roon Sound" isn't a myth, nor is it a flaw in Roon's bit-perfect software. It is a potential symptom of Roon's powerful and resource-intensive nature. Roon's "heavyweight" Core requires significant processing power, which in turn generates electrical noise (RFI/EMI). When the computer running the Roon Core is in close proximity to your sensitive Digital-to-Analog Converter (DAC), this noise can contaminate the analog output stage, masking detail, shrinking the soundstage, and robbing the music of its vitality.

---

### Moving Beyond "Band-Aids" to a Foundational Solution

Roon Labs itself advocates for a "two-box" architecture to solve this primary issue: separating the demanding **Roon Core** from a lightweight network **Endpoint** (also called a streaming transport). This is the correct first step, as it offloads the heavy processing to a remote machine, isolating its noise from your audio rack.

However, even in this superior two-tier design, a more subtle problem remains. Standard network protocols, including Roon's own RAAT, deliver audio data in intermittent "bursts". This forces the endpoint's CPU to constantly spike its activity to process these bursts, causing rapid fluctuations in current draw. These fluctuations generate their own low-frequency electrical noise right at the endpoint—the component closest to your DAC.

High-end audio manufacturers attempt to combat the *symptoms* of this bursty traffic with various "Band-Aid" solutions: massive linear power supplies to better handle the current spikes, ultra-low-power CPUs to minimize the spikes' intensity, and extra filtering stages to clean up the resulting noise. While these strategies can help, they don't address the root cause of the noise: the bursty processing itself.

This guide presents a more elegant and dramatically more effective solution. Instead of trying to clean up the noise, we will build an architecture that prevents the noise from being generated in the first place.

---

### The Three-Tier Architecture: Roon + Diretta

This project evolves Roon's recommended two-box setup into an ultimate, three-tier system that provides multiple, compounding layers of isolation.

1.  **Tier 1: Roon Core**: Your powerful Roon server runs on a dedicated machine, placed far away from your listening room. It does all the heavy lifting, and its electrical noise is kept isolated from your audio system.
2.  **Tier 2: Diretta Host**: The first Raspberry Pi in our build acts as the **Diretta Host**. It connects to your main network, receives the audio stream from the Roon Core, and then transmits it in tiny, precisely timed segments, eliminating the bursty nature of the original stream.
3.  **Tier 3: Diretta Target**: The second Raspberry Pi, the **Diretta Target**, connects *only* to the Host Pi via a short Ethernet cable, creating a point-to-point, galvanically isolated link. It receives the audio from the Host and connects to your DAC or DDC via USB.

### What Diretta and AudioLinux Bring to the Table

This design's superiority comes from two key software components running on the Raspberry Pi devices:

* **AudioLinux**: This is a purpose-built, real-time operating system designed specifically for audiophile use. Unlike a general-purpose OS, it's optimized to minimize processor latencies and system "jitter," providing a stable, low-noise foundation for our endpoint.
* **Diretta**: This protocol changes how audio reaches the device connected to your DAC. Standard protocols like Roon's RAAT deliver audio in bursts: at 96 kHz, a 62 kB burst arrives in about half a millisecond, followed by 50 to 100 ms of silence. Diretta's "Host-Target" model has the Host send one small packet at a fixed interval, every millisecond or so, so the Target does a small, even amount of work instead of alternating between idle and intense bursts. Diretta's designer explains why that matters in terms of current rather than voltage: filters and regulators keep a supply's voltage steady, but the current a busy processor draws still swings with its workload, at audio-band rates, and flows through everything it shares with the audio circuitry. Averaging the workload averages that current. In this build the Target is a separate computer, so its current swings can reach your DAC only through the paths that galvanic isolation reduces but cannot entirely block, which is why the rest of this guide works to keep the Target quiet.

The combination of the physical galvanic isolation from the point-to-point Ethernet link and the processing noise elimination from the Diretta protocol creates a profoundly clean signal path to your DAC—one that can leapfrog solutions costing many thousands of dollars.

---

### A Rewarding Path to Sonic Excellence

This project is more than just a technical exercise; it's a rewarding way to engage with the hobby and take direct control over your system's performance. By building this "Diretta Bridge," you are not just assembling components; you are implementing a state-of-the-art architecture that addresses the core challenges of digital audio head-on. You will gain a deeper understanding of what truly matters for digital playback and be rewarded with a level of clarity, detail, and musical realism from Roon that you may not have thought possible.

Now, let's get started.

---

If you are located in the US, expect to pay around $320 (plus tax and shipping) to complete the basic build, limited to 44.1/48 kHz playback (for evaluation), plus another €100 to enable hi-res playback (prices subject to change):
- Hardware ($240)
- One year AudioLinux subscription ($79)
- Diretta Target license (€100)

## Table of Contents
1.  [Prerequisites](#1-prerequisites)
2.  [Initial Image Preparation](#2-initial-image-preparation)
3.  [Core System Configuration (Perform on Both Devices)](#3-core-system-configuration-perform-on-both-devices)
4.  [System Updates (Perform on Both Devices)](#4-system-updates-perform-on-both-devices)
5.  [Point-to-Point Network Configuration](#5-point-to-point-network-configuration)
6.  [Convenient & Secure SSH Access](#6-convenient--secure-ssh-access)
7.  [Common System Optimizations](#7-common-system-optimizations)
8.  [Diretta Software Installation & Configuration](#8-diretta-software-installation--configuration)
9.  [Roon Integration Option](#9-roon-integration-option)
10. [UPnP Integration Option](#10-upnp-integration-option)
11. [NAA Integration Option](#11-naa-integration-option)
12. [LMS Integration Option](#12-lms-integration-option)
13. [AES67 Integration Option](#13-aes-integration-option)
14. [Appendix 1: Optional Argon ONE Fan Control](#14-appendix-1-optional-argon-one-fan-control)
15. [Appendix 2: Optional IR Remote Control](#15-appendix-2-optional-ir-remote-control)
16. [Appendix 3: Optional Purist Mode](#16-appendix-3-optional-purist-mode)
17. [Appendix 4: Optional System Control Web UI](#17-appendix-4-optional-system-control-web-ui)
18. [Appendix 5: System Health Checks](#18-appendix-5-system-health-checks)
19. [Appendix 6: Optional Realtime Performance Tuning](#19-appendix-6-optional-realtime-performance-tuning)
20. [Appendix 7: Optional IRQ and Thread Optimizations](#20-appendix-7-optional-irq-and-thread-optimizations)
21. [Appendix 8: Optional Purist Network Speeds](#21-appendix-8-optional-purist-network-speeds)
22. [Appendix 9: Optional Jumbo Frames Optimization](#22-appendix-9-optional-jumbo-frames-optimization)
23. [Appendix 10: Optional System Updates](#23-appendix-10-optional-system-updates)

---

### **How to Use This Guide**

This guide is designed to be as straightforward as possible, minimizing the need for manual file editing. The primary workflow will be to **copy and paste** command blocks from this document directly into a terminal window connected to your Raspberry Pi devices.

Here's the process you'll follow for most of the steps:

1.  **Connect via SSH**: You will use an SSH client on your main computer to log in to either the **Diretta Host** or the **Diretta Target** as instructed in each section.
2.  **Copy the Command**: In your web browser, hover over the top-right corner of a command block in this guide. A **copy icon** will appear. Click it to copy the entire block to your clipboard.
3.  **Paste and Execute**: Paste the copied commands into the correct SSH terminal window and press `Enter`.

The scripts and commands have been carefully written to be safe and to prevent errors, even if run more than once. By following this copy-and-paste method, you can avoid common typos and configuration mistakes.

---

### Video Walkthrough

Here's a link to a series of short videos walking through this process:

* [Diretta Build Walkthrough with Two Raspberry Pi Computers](https://youtube.com/playlist?list=PLMl09rJ6zKCk13V-IH_kRKW7FP8Q0_Fw0&si=u_E8rUEhgMiQ4NIb)

---

## 1. Prerequisites

### Hardware

A complete bill of materials is provided below. While other parts can be substituted, using these specific components improves the chances of a successful build.

**Core Components (from [pishop.us](https://www.pishop.us/) or similar supplier):**
* 2 x [Raspberry Pi 5/1GB](https://www.pishop.us/product/raspberry-pi-5-1gb/)
* 2 x [Flirc Raspberry Pi 5 Case](https://www.pishop.us/product/flirc-raspberry-pi-5-case/)
* 2 x [64 GB A2 microSDXC Card](https://www.bhphotovideo.com/c/product/1830849-REG/lexar_lmssipl064g_bnanu_64gb_silver_plus_microsdxc.html)
* 2 x [Raspberry Pi 45W USB-C Power Supply - White](https://www.pishop.us/product/raspberry-pi-45w-usb-c-power-supply-white/)

**Required Networking Components:**
* 1 x [Plugable USB3 to Ethernet Adapter](https://www.amazon.com/dp/B00AQM8586) (for the Diretta Host)
* 1 x [Short CAT6 Ethernet Patch Cable](https://www.amazon.com/Cable-Matters-Snagless-Ethernet-Internet/dp/B0B57S1G2Y) (for the point-to-point link)

**Optional, but helpful for assembly and troubleshooting:**
* 1 x [Small Screwdriver Set](https://www.amazon.com/dp/B01MFER4XH)
* 1 x [USB Flash Drive](https://www.amazon.com/Samsung-BAR-Plus-128GB-MUF-128BE4/dp/B07BPK3XWW)
* 1 x [Micro-HDMI to Standard HDMI (A/M), 2m Cable, White](https://www.pishop.us/product/micro-hdmi-to-standard-hdmi-a-m-2m-cable-white/)
* 1 x [Raspberry Pi Official Keyboard - Red/White](https://www.pishop.us/product/raspberry-pi-official-keyboard-red-white/)
* 1 x [Raspberry Pi Official Mouse - Red/White](https://www.pishop.us/product/raspberry-pi-official-mouse-red-white/)
* 1 x [Raspberry Pi Monitor - Red/White](https://www.pishop.us/product/raspberry-pi-monitor-red-white/)

**Optional Upgrades:**
* 2 x [Argon ONE V3 Raspberry Pi 5 Case](https://www.amazon.com/Argon-ONE-V3-Raspberry-Case/dp/B0CNGSXGT2) (instead of the Flirc cases)
* 1 x [Argon IR Remote](https://www.amazon.com/Argon-Raspberry-Infrared-Batteries-Included/dp/B091F3XSF6) (to add remote control capabilities to the Diretta Host)
* 1 x [Flirc USB IR Receiver](https://www.pishop.us/product/flirc-rpi-usb-xbmc-ir-remote-receiver/) (to use the Argon IR Remote with the Diretta Host in a Flirc Case)
* 1 x [Blue Jeans BJC CAT6a Belden Bonded Pairs 500 MHz](https://www.bluejeanscable.com/store/data-cables/index.htm) (for the point-to-point connection between Host and Target)
* 1 x [iFi SilentPower iPower Elite](https://www.amazon.com/gp/product/B08S622SM7) (to provide clean power to the Diretta Target)
* 1 x [iFi SilentPower Pulsar USB Cable](https://www.silentpower.tech/products/pulsar-usb) (USB connection with galvanic isolation)
* 1 x [DC 5.5mm x 2.1mm to UsB C Adapter](https://www.amazon.com/5-5mm-Adapter-Female-Convert-Connector/dp/B0CRB7N4GH) (needed to adapt the plug on the iPower Elite to the Diretta Target's USB C power input)
* 1 x [SMSL PO100 PRO DDC](https://www.amazon.com/dp/B0BLYVZCV5) (a digital-to-digital converter for DACs that lack a good USB input implementation)
* 1 x [USB Wireless Adapter](https://www.pishop.us/product/raspberry-pi-dual-band-5ghz-2-4ghz-usb-wifi-adapter-with-antenna/) (a wired connection is highly preferable and more reliable, but if adding wired Ethernet near your audio system is impractical, replace the Plugable USB to Ethernet adapter with this Wi-Fi adapter)
* 1 x [Power Splitter Cord](https://www.amazon.com/dp/B01K3ADXX2) (plug both 45W power adapters into a single receptacle)

**Required Audio Component:**
* 1 x USB DAC or DDC

**Required Build Tools:**
* Laptop or desktop PC running Linux, macOS (iTerm2, https://iterm2.com/, recommended), or Microsoft Windows with [WSL2](https://learn.microsoft.com/en-us/windows/wsl/install)
* An SD or microSD card reader
* An HDMI TV or display and USB keyboard (optional, but useful for troubleshooting)

### Software & Licensing Costs

* **AudioLinux:** An "Unlimited" license is recommended for enthusiasts, is currently **$158** (prices subject to change). However, it's fine to get started with a one year subscription, currently **$79**. Both options allow for installation on multiple devices within the same location.
* **Diretta Target:** A license is required for high-res playback (greater than 48 kHz PCM) via the Diretta Target device and currently costs **€100**.
    * You may evaluate the Diretta Target using 44.1/48 kHz streams for an extended period of time. Therefore, I recommend using Roon's **Sample rate conversion** feature under **MUSE** DSP settings to convert all content to 44.1 kHz during your evaluation period. Once you are satisfied, purchase the Diretta Target license to remove the restriction. Leave sample rate conversion settings engaged until you receive the second email from the Diretta team indicating that your hardware has been activated in their database.
    * **CRITICAL:** This license is *locked* to the specific hardware of the Raspberry Pi it is purchased for. It is essential that you perform the final licensing step on the exact hardware you intend to use permanently.
    * Diretta may offer a one-time replacement license for hardware failure within the first two years (please verify terms at time of purchase). If you change the hardware for any other reason, a new license must be purchased.

---

## 2. Initial Image Preparation

1.  **Purchase and Download:** Obtain the AudioLinux image from the [official website](https://www.audio-linux.com/). You will receive a link to download a `.img.gz` or `.img.xz` file via email typically within 24 hours of purchase.
2.  **Flash the Image:** Use [Raspberry Pi Imager](https://www.raspberrypi.com/software/) to write the downloaded AudioLinux image to **both** microSD cards.

---

## 3. Core System Configuration (Perform on Both Devices)

After flashing, you must configure each Raspberry Pi individually to avoid network conflicts.

This guide's parts list uses a Raspberry Pi 5 for both the Diretta Target (the device connected to your DAC) and the Diretta Host, but the two roles are hardware agnostic: Pi 4 to Pi 4, Pi 4 to Pi 5, Pi 5 to Pi 4 and Pi 5 to Pi 5 are all equally supported, and every combination reaches the same MTU 9000 link on the current LTS kernel. The one difference is in [**Appendix 7**](#20-appendix-7-optional-irq-and-thread-optimizations): on a Pi 4 Target it moves the USB processing onto the audio cores, but the USB interrupt itself stays on core 0, because that board's hardware does not allow it to move. Compute Modules are untested. You will configure the Host first.

> **CRITICAL WARNING:** Because both devices are flashed from the exact same image, they will have identical `machine-id` values. If you power both devices on at the same time while connected to the same LAN, your DHCP server will likely assign them the same IP address, causing a network conflict.
>
> **You must perform the initial boot and configuration for each device one at a time.**

1.  Insert the microSD card into the **first** Raspberry Pi, connect it to your network, and power it on. **Note:** If you're using the Argon ONE case, you may hear audible noise from the fan. Don't worry. Once you've finished with Diretta setup, there are instructions in [Appendix 1](#14-appendix-1-optional-argon-one-fan-control) for addressing the fan noise.
2.  Complete **all of Section 3** for this first device.
3.  Once the first device has rebooted with its new unique configuration, power it down.
4.  Now, power on the **second** Raspberry Pi and repeat **all of Section 3** for it.

Please refer to the receipt from your Audiolinux purchase for the default SSH user and sudo/root passwords. Make a note of them as you will use them many times throughout this process.

You'll use the SSH client on your local computer to login to the RPi computers throughout this process. This client requires you to have a way to find the IP address of the RPi computers, which may change from one reboot to the next. The easiest way to get this information is from your home network router's web UI or app, but you can optionally install the [fing](https://www.fing.com/app/) app on your smartphone or tablet.

Once you have the IP address of one of your RPi computers, use the SSH client on your local computer to login using this process. Make note of the example `ssh` command since you'll use commands similar to this throughout this guide.
```bash
cmd=$(cat <<'EOT'
read -rp "Enter the address of your RPi and hit [enter]: " RPi_IP_Address
echo 'Reminder: the default password is in your AudioLinux email from Piero'
echo '$' ssh "audiolinux@${RPi_IP_Address}"
ssh -o StrictHostKeyChecking=accept-new "audiolinux@${RPi_IP_Address}"
EOT
)
bash -c "$cmd"
```

### 3.1. Regenerate the Machine ID

The `machine-id` is a unique identifier for the OS installation. It **must** be different for each device.

```bash
echo ""
echo "Old Machine ID: $(cat /etc/machine-id)"
sudo rm /etc/machine-id
sudo systemd-machine-id-setup
echo "New Machine ID: $(cat /etc/machine-id)"
```

### 3.2. Set Unique Hostnames

Set a clear hostname for each device to easily identify them. **Note:** If this is not your first build using these instructions and you already have a Diretta Host/Target pair on your network, consider selecting a different name for this new Diretta Host, like `diretta-host2`, just for this part. Doing so will make it easier to access the two independently later.

**On your FIRST device (the future Diretta Host):**
```bash
# On the Diretta Host
sudo hostnamectl set-hostname diretta-host
```

**On your SECOND device (the future Diretta Target):**
```bash
# On the Diretta Target
sudo hostnamectl set-hostname diretta-target
```

**At this point, shutdown the device. Repeat the [above steps](#3-core-system-configuration-perform-on-both-devices) for the second Raspberry Pi.**
```bash
sudo sync && sudo poweroff
```

---

## 4. System Updates (Perform on Both Devices)

For the steps in this section, it's usually most efficient (and least confusing) to complete all of Section 4 on the Diretta Host and then repeat the entire section on the Diretta Target.

Each RPi has its own machine ID, so you may power them up now. If you have two network cables, it's more convenient to connect both of them to your home network at the same time for the next few steps, but you can proceed one-at-a-time otherwise. **Note**: your router will likely assign them different IP addresses from the one you used to login initially. Be sure to use the new IP address with your SSH commands. Here's a reminder:

```bash
cmd=$(cat <<'EOT'
read -rp "Enter the (new) address of your RPi and hit [enter]: " RPi_IP_Address
echo '$' ssh "audiolinux@${RPi_IP_Address}"
ssh -o StrictHostKeyChecking=accept-new "audiolinux@${RPi_IP_Address}"
EOT
)
bash -c "$cmd"
```

### 4.1. Install "Chrony" to update the system clock

The system clock has to be accurate before we can install updates. The Raspberry Pi has no NVRAM battery, so the clock must be set each time it boots. This is typically done by connecting to a network service. This script will make sure that the clock is set and stays correct during the operation of the computer.

```bash
sudo id
curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/setup_chrony.sh | sudo bash
sleep 5
chronyc sources
```

### 4.2. Set your Timezone

```bash
cmd=$(cat <<'EOT'
clear
echo "Welcome to the interactive timezone setup."
echo "You will first select a region, then a specific timezone."

# Allow the user to select a region
PS3="Please select a number for your region: "

select region in $(timedatectl list-timezones | grep -F / | cut -d/ -f1 | sort -u); do
  if [[ -n "$region" ]]; then
    echo "You have selected the region: $region"
    break
  else
    echo "Invalid selection. Please try again."
  fi
done

echo ""

# Allow the user to select a timezone within that region
PS3="Please select a number for your timezone: "

select timezone in $(timedatectl list-timezones | grep "^$region/"); do
  if [[ -n "$timezone" ]]; then
    echo "You have selected the timezone: $timezone"
    break
  else
    echo "Invalid selection. Please try again."
  fi
done

# Set the selected timezone
echo
echo "Setting timezone to ${timezone}..."
sudo timedatectl set-timezone "$timezone"
echo "✅ Timezone has been set."

# Verify the change
echo
echo "Current system time and timezone:"
timedatectl status
EOT
)
bash -c "$cmd"
```

### 4.3. Install DNS Utils
Install the `dnsutils` package so that the **menu** update will have access to the `dig` command:
```bash
sudo pacman -S --noconfirm --needed dnsutils
```

### 4.4. Run System and Menu Updates

Use the AudioLinux menu system to perform all updates. Have your email from Piero with your image download user and password. You'll need these for the menu update. It will ask for **your menu update user**, which is a bit confusing. It's asking for the username and password that you used to download the AudioLinux install image.

1.  Run `menu` in the terminal.
2.  Select **INSTALL/UPDATE menu**.
3.  On the next screen, select **UPDATE system**, follow the prompts and let the process complete.
4.  After the system update finishes, select **UPDATE menu** from the same screen to get the latest version of the AudioLinux scripts. *Note:* You will need the email address you used to purchase AudioLinux and your download username and password. The menu keeps showing the old version number until you exit and open it again.
5.  Select **SELECT/Update kernel**. If the version next to "Your kernel" is different from the version listed after "Audiolinux LTS RT LTO", select option 1, **Audiolinux LTS RT LTO (default)** to update the kernel.
6.  Exit the menu system to get back to the terminal.

### 4.5. Reboot
Reboot to load the kernel and other updates:
```bash
sudo sync && sudo reboot
```

---

## 5. Point-to-Point Network Configuration

In this section, we will create the network configuration files that will activate the dedicated private link. To avoid needing a physical keyboard and monitor (console access), we will perform these steps while both devices are still connected to your main LAN and accessible via SSH.

If you just finished updating your Diretta Target, click [here](https://github.com/dsnyder0pc/rpi-for-roon/blob/main/Diretta.md#52-pre-configure-the-diretta-target) to jump to the point-to-point network configuration steps for the Target.

---
> ### **A Note on Network Configuration: Why Not a Simple Bridge?**
>
> Users familiar with AudioLinux may wonder why this guide uses specific scripts to configure a routed point-to-point link with NAT instead of using the simpler network bridge option available in the `menu` system. This is a deliberate architectural choice made to achieve the highest possible level of network isolation.
>
> * A **network bridge** would place the Diretta Target directly on your main LAN, exposing it to all unrelated network broadcast and multicast traffic.
> * Our **routed setup** creates a completely separate, firewalled subnet. The Diretta Host protects the Target from all non-essential network chatter, ensuring the Target's processor only handles the audio stream. This minimizes system activity and potential electrical noise, which is the ultimate goal of this purist architecture.
>
> While a bridge is functionally simpler to set up, the routed method provides a theoretically superior foundation for audio performance by maximizing isolation.
---

### 5.1. Pre-configure the Diretta Host

1.  **Create Network Files:**
    Create the following two files on the **Diretta Host**. The `end0.network` file sets the static IP for the future point-to-point link. The `usb-uplink.network` file ensures the USB Ethernet adapter continues to get an IP from your main LAN.

    *File: `/etc/systemd/network/end0.network`*
    ```bash
    cat <<'EOT' | sudo tee /etc/systemd/network/end0.network
    [Match]
    Name=end0

    [Link]
    MTUBytes=1500

    [Network]
    Address=172.20.0.1/24
    EOT
    ```

    *File: `/etc/systemd/network/usb-uplink.network`*
    ```bash
    cat <<'EOT' | sudo tee /etc/systemd/network/usb-uplink.network
    [Match]
    Name=en[pu]*

    [Link]
    MTUBytes=1500

    [Network]
    DHCP=yes
    DNSSEC=no
    EOT
    ```

    **Important:** Remove the old en.network file if present:
    ```bash
    # Remove the old generic network file to prevent conflicts.
    sudo rm -fv /etc/systemd/network/{en,enp,auto,eth}.network
    ```

    Add an /etc/hosts entry for the Diretta Target:
    ```bash
    HOSTS_FILE="/etc/hosts"
    TARGET_IP="172.20.0.2"
    TARGET_HOST="diretta-target"

    # Add an entry for the Diretta Target if it doesn't exist
    if ! grep -q "$TARGET_IP\s\+$TARGET_HOST" "$HOSTS_FILE"; then
      printf "%s\t%s target\n" "$TARGET_IP" "$TARGET_HOST" | sudo tee -a "$HOSTS_FILE"
    fi
    ```

2.  **Enable IP Forwarding:**
    ```bash
    # Enable it for the current session
    sudo sysctl -w net.ipv4.ip_forward=1

    # Make it permanent across reboots
    echo "net.ipv4.ip_forward=1" | sudo tee /etc/sysctl.d/99-ip-forwarding.conf
    ```

3.  **Configure Network Address Translation (NAT):**
    ```bash
    # Ensure nft is installed
    sudo pacman -S --noconfirm --needed nftables

    # Install firewall and NAT rules
    cat <<'EOT' | sudo tee /etc/nftables.conf
    #!/usr/sbin/nft -f

    # Flush all old rules from memory
    flush ruleset

    # Create a table named 'ip' (IPv4) called 'my_table'
    table ip my_table {

        # === Rule 2: Port Forwarding (DNAT) ===
        # This chain hooks into the 'prerouting' path for NAT
        chain prerouting {
            type nat hook prerouting priority dstnat;

            # Forward Host port 5101 to Target port 172.20.0.2:5001
            tcp dport 5101 dnat to 172.20.0.2:5001
        }

        # === Rule 3: Allow Forwarded Traffic (FILTER) ===
        # This chain hooks into the 'forward' path for packet filtering
        chain forward {
            type filter hook forward priority 0;

            # By default, drop all forwarded traffic
            policy drop;

            # Allow connections that are already established or related
            ct state established,related accept

            # Allow NEW traffic matching your port forward rule
            ip daddr 172.20.0.2 tcp dport 5001 ct state new accept

            # Allow all other NEW traffic from the Target subnet
            ip saddr 172.20.0.0/24 accept
        }

        # === Rule 1: Internet Access (MASQUERADE) ===
        # This chain hooks into the 'postrouting' path for NAT
        chain postrouting {
            type nat hook postrouting priority 100;

            # NAT (Masquerade) traffic from your subnet going
            # out any interface starting with 'enp', 'enu' or 'wlp'
            ip saddr 172.20.0.0/24 oifname "enp*" masquerade
            ip saddr 172.20.0.0/24 oifname "enu*" masquerade
            ip saddr 172.20.0.0/24 oifname "wlp*" masquerade
        }
    }
    EOT

    # Stop and disable old iptables service if present (2>/dev/null suppresses errors if not present)
    sudo systemctl disable --now iptables.service 2>/dev/null
    sudo rm /etc/iptables/iptables.rules 2>/dev/null

    # Enable and apply rules via nft
    sudo systemctl enable --now nftables.service
    ```

4.  **Configure the Plugable USB to Ethernet Adapter**

    The default USB driver does not support all of the features of the Plugable Ethernet adapter. To get reliable performance, we need to tell the kernel's device manager how to handle the device when it's plugged in:
    ```bash
    cat <<'EOT' | sudo tee /etc/udev/rules.d/99-ax88179a.rules
    ACTION=="add", SUBSYSTEM=="usb", ATTR{idVendor}=="0b95", ATTR{idProduct}=="1790", ATTR{bConfigurationValue}!="1", ATTR{bConfigurationValue}="1"
    EOT
    sudo udevadm control --reload-rules
    ```

    The adapter also occasionally gets stuck without a link when the Host boots, which leaves the Host off your network until the LAN cable is replugged. This service checks the link after each boot and restarts it if necessary. It does nothing when the link is healthy:
    ```bash
    curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/uplink-link-check
    sudo install -m 0755 uplink-link-check /usr/local/bin/
    rm uplink-link-check
    cat <<'EOT' | sudo tee /etc/systemd/system/uplink-link-check.service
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
    sudo systemctl enable uplink-link-check.service
    ```

5.  **Fix the `update_motd.sh` script**

    The script that updates the login banner (`/etc/motd`) does not handle the case of two network interfaces correctly. This prevents the login screen from becoming cluttered with incorrect IP address information after reboots. The new script below addresses this issue.
    ```bash
    [ -f /opt/scripts/update/update_motd.sh.dist ] || \
    sudo mv /opt/scripts/update/update_motd.sh /opt/scripts/update/update_motd.sh.dist
    curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/update_motd.sh
    sudo install -m 0755 update_motd.sh /opt/scripts/update/
    rm update_motd.sh
    ```

    Finally, power-off the Host:
    ```bash
    sudo sync && sudo poweroff
    ```

### 5.2. Pre-configure the Diretta Target

**Note:** If you have not performed [step 4](#4-system-updates-perform-on-both-devices) on the Diretta Target, do that [now](#4-system-updates-perform-on-both-devices), then return here.

On the **Diretta Target**, create the `end0.network` file. This configures its static IP and tells it to use the Diretta Host as its gateway for all internet traffic.

*File: `/etc/systemd/network/end0.network`*
```bash
cat <<'EOT' | sudo tee /etc/systemd/network/end0.network
[Match]
Name=end0

[Link]
MTUBytes=1500

[Network]
Address=172.20.0.2/24
Gateway=172.20.0.1
DNS=1.1.1.1
EOT
```

**Important:** Remove the old en.network file if present:
```bash
# Remove the old generic network file to prevent conflicts.
sudo rm -fv /etc/systemd/network/{en,auto,eth}.network
```

Add an /etc/hosts entry for the Diretta Host. **Note:** Even if you selected a different network name for your Diretta Host, it's best for the Diretta Target to know your Host as `diretta-host`.
```bash
HOSTS_FILE="/etc/hosts"
HOST_IP="172.20.0.1"
HOST_NAME="diretta-host"

# Add an entry for the Diretta Host if it doesn't exist
if ! grep -q "$HOST_IP\s\+$HOST_NAME" "$HOSTS_FILE"; then
  printf "%s\t%s host\n" "$HOST_IP" "$HOST_NAME" | sudo tee -a "$HOSTS_FILE"
fi
```

> ---
> ### ⚠️ Critical Topology Warning: Upstream Filter Placement Only
>
> If you plan to enhance this project with LAN regenerators, galvanic isolators, or filters (such as the StackAudio SmoothLAN, iFi SilentPower LAN iSilencer, or LAN iPurifier Pro), they **must be placed upstream of the Diretta Host** (between your main network switch/router and the Host's USB-to-Ethernet adapter).
>
> **Never place a network filter or active reclocking device on the point-to-point link between the Host and the Target.** Doing so will almost always degrade audio performance and can cause severe connection regressions.
>
> * **The Main LAN is the Primary Source of Noise:** The connection from your home router or main switch is flooded with electromagnetic interference (EMI), radio frequency interference (RFI), and broadcast "junk" traffic. Placing a regenerator *before* the Host strips away this digital pollution at the boundary. The Host then processes a pristine stream, keeping its own CPU overhead, power fluctuations, and thermal noise to an absolute minimum.
> * **Preserving Layer 2 Timing:** Introducing an active device on the direct point-to-point bridge interferes with Diretta's ultra-tight timing constraints (`CycleTime` and `syncBufferCount`). This harms the precise delivery of the Layer 2 frames, yielding diminished sonic returns, latency artifacts, or a complete failure of the Target to negotiate network speed changes.
> * **The Cascade Isolation Principle:** True isolation is built in layers to completely decouple your sensitive DAC from the household network:
>   * **Main Network** → `[ LAN Filter/Regenerator ]` → **Diretta Host** *(Isolates Host from the home network)*
>   * **Diretta Host** → `[ Dedicated Ethernet Cable ]` → **Diretta Target** *(Isolated via point-to-point link and the protocol stack)*
> ---

### 5.3. The Physical Connection Change

> **Warning:** Double-check the contents of the files you just created. A typo could make a device inaccessible after rebooting, requiring a console session or re-flashing the SD card to fix.

1.  Once you have verified the files, perform a clean shutdown of **both** devices:
    ```bash
    sudo sync && sudo poweroff
    ```
2.  Disconnect both devices from your main LAN switch/router.
3.  Connect the **onboard Ethernet port** of the Diretta Host directly to the **onboard Ethernet port** of the Diretta Target using a single Ethernet cable.
4.  Plug the **USB-to-Ethernet adapter** into one of the blue USB 3.0 ports on the Diretta Host computer
5.  Connect the **USB-to-Ethernet adapter** on the Diretta Host to your main LAN switch/router.
6.  Power on both devices.

Upon booting, they will automatically use the new network configurations. **Note:** the IP address of your Diretta Host will likely have changed because it is now connected to your home network via the USB-to-Ethernet adapter. You'll have to return to your router's web UI or the Fing app to find the new address, which should be stable at this point.

```bash
cmd=$(cat <<'EOT'
read -rp "Enter the final address of your Diretta Host and hit [enter]: " RPi_IP_Address
echo '$' ssh "audiolinux@${RPi_IP_Address}"
ssh -o StrictHostKeyChecking=accept-new "audiolinux@${RPi_IP_Address}"
EOT
)
bash -c "$cmd"
```

You should now be able to ping the Target from the Host:
```bash
echo ""
echo "\$ ping -c 3 172.20.0.2"
ping -c 3 172.20.0.2
```

Also, you should be able to login to the Target from the Host:
```bash
echo ""
echo "\$ ssh target"
ssh -o StrictHostKeyChecking=accept-new target
```

From the target, let's try ping a host on the Internet to verify that the connection is working:
```bash
echo ""
echo "\$ ping -c 3 one.one.one.one"
ping -c 3 one.one.one.one
```

---

## 6. Convenient & Secure SSH Access

### 6.1. The `ProxyJump` Requirement

Now that the network is configured, the **Diretta Target** is on an isolated network (`172.20.0.0/24`) and cannot be reached directly from your main LAN. The only way to access it is to "jump" through the **Diretta Host**.

The `ProxyJump` directive in your local SSH configuration is the standard and required method to achieve this.

1.  Run this command on your local computer (not on the Raspberry Pi). It will prompt you for the Diretta Host's IP address and then print the exact configuration block you need.
```bash
cmd=$(cat <<'EOT'
clear
# --- Interactive SSH Alias Setup Script ---

SSH_CONFIG_FILE="$HOME/.ssh/config"
SSH_DIR="$HOME/.ssh"

# --- Ensure the .ssh directory and config file exist with correct permissions ---
mkdir -p "$SSH_DIR"
chmod 0700 "$SSH_DIR"
touch "$SSH_CONFIG_FILE"
chmod 0600 "$SSH_CONFIG_FILE"

# --- Define the recommended global settings block ---
GLOBAL_SETTINGS=$(cat <<'EOF'
# --- Recommended Global SSH Settings ---
Host *
    AddKeysToAgent yes
    IdentityFile ~/.ssh/id_ed25519

EOF
)

# --- Prepend global settings if they don't exist ---
if ! grep -q "AddKeysToAgent yes" "$SSH_CONFIG_FILE"; then
  echo "✅ Adding recommended global SSH settings..."
  # Use a temporary file to prepend the settings
  echo "$GLOBAL_SETTINGS" | cat - "$SSH_CONFIG_FILE" > temp_ssh_config && mv temp_ssh_config "$SSH_CONFIG_FILE"
else
  echo "✅ Recommended global SSH settings already exist. No changes made."
fi

# --- Add Diretta-specific host configurations ---
if grep -q "Host diretta-host" "$SSH_CONFIG_FILE"; then
  echo "✅ SSH configuration for 'diretta-host' already exists. No changes made."
else
  read -rp "Enter the LAN IP address of your Diretta Host and press [Enter]: " Diretta_Host_IP

  # Append the new configuration using a heredoc for clarity
  cat <<EOT_HOSTS >> "$SSH_CONFIG_FILE"

# --- Diretta Configuration (added by script) ---
Host diretta-host host
    HostName ${Diretta_Host_IP}
    User audiolinux

Host diretta-target target
    HostName 172.20.0.2
    User audiolinux
    ProxyJump diretta-host
EOT_HOSTS

  echo "✅ SSH configuration for 'diretta-host' and 'diretta-target' has been added."
fi

# --- Clean up StrictHostKeyChecking from older versions of this guide ---
# This is no longer needed with the recommended SSH key setup
if command -v sed >/dev/null; then
    sed -i.bak -e '/StrictHostKeyChecking/d' "$SSH_CONFIG_FILE"
    # Remove empty lines that might be left over
    sed -i.bak -e '/^$/N;/^\n$/D' "$SSH_CONFIG_FILE"
    rm -f "${SSH_CONFIG_FILE}.bak"
fi

echo ""
echo "--- Your ~/.ssh/config file now contains: ---"
cat "$SSH_CONFIG_FILE"
EOT
)
bash -c "$cmd"
```

2.  **Verify the Connection:**

You should now be able to connect to both devices using the new aliases. Test the connection with the following commands:

**To login to the Diretta Host:**
```bash
ssh -o StrictHostKeyChecking=accept-new diretta-host
```

Type `exit` to logout.

**To login to the Diretta Target:** _(you'll be prompted for the password twice)_
```bash
ssh -o StrictHostKeyChecking=accept-new diretta-target
```
**Note:** You are prompted once for the diretta-host (the jump box) and a second time for the diretta-target itself. The next section will replace this with seamless key-based authentication.

**Note:** You can use `ssh host` and `ssh target` for short.

### 6.2. Recommended: Secure Authentication with SSH Keys

While you can use passwords, the most secure and convenient method is public key authentication. Our SSH configuration automates most of the process. After a one-time setup, you will be able to log in to both the Host and Target securely without typing a password.

**On your local computer:**

1.  **Create an SSH Key (if you don't already have one):**
    It's best practice to use a modern algorithm like `ed25519`. When prompted, enter a strong, memorable **passphrase**. This is not your login password; it's a password that protects your private key file itself.

    ```bash
    ssh-keygen -t ed25519 -C "audiolinux"
    ```

2.  **Copy Your Public Key to the Devices:**
    These commands securely grant your key access to each device. The first command will prompt for the Diretta Host's password. Because that makes the connection to the Host passwordless, the second command will only prompt for the Diretta Target's password.

    ```bash
    echo ""
    ssh-copy-id diretta-host
    echo ""
    ssh-copy-id diretta-target
    ```

3.  **Log In Securely:**
    You can now SSH to your devices. The first time you connect to each one, you will be prompted for the **passphrase** you created in Step 1.

    ```bash
    ssh diretta-host
    ```

      * **On Linux:** Thanks to the `AddKeysToAgent yes` setting, your key will be added to the SSH agent for your current terminal session. You won't be prompted for the passphrase again until you reboot or start a new login session.

---

### (Optional) For an Improved Linux Experience

If you are a Linux user and want your SSH key passphrase to persist across reboots (similar to the macOS experience), installing `keychain` is highly recommended.

  * **Install keychain (Ubuntu/Debian):**

    ```bash
    sudo apt update && sudo apt install keychain
    ```

  * **Configure your shell:** Add the following line to your `~/.bashrc` (or `~/.zshrc`, `~/.profile`, etc.) to start `keychain` when you open a terminal. It will prompt for your passphrase only once, the first time you open a terminal after a reboot.

    ```bash
    eval "$(keychain --eval --quiet id_ed25519)"
    ```

  * Reload your shell by opening a new terminal or running `source ~/.bashrc`.

You can now SSH to both devices (`ssh diretta-host`, `ssh diretta-target`) without being prompted for a password, securely authenticated by your SSH key.

---

## 7. Common System Optimizations

Please perform these steps on _both_ the Diretta Host and Target computers. If you do a `menu` update later, you will have to rerun the `sudoers` fix.

### 7.1. Fix Systemd "Degraded" State

On a fresh AudioLinux installation, the system status is often reported as `degraded`. This is typically caused by a harmless inconsistency between the system's group files (`/etc/group` and `/etc/gshadow`). The following command safely synchronizes these files, which resolves the failed `shadow.service` and ensures a clean system state.

```bash
sudo grpconv
```

### 7.2. Correct `sudoers` Rule Precedence

A default rule in the main `/etc/sudoers` file can sometimes override more specific rules needed for the web UI and other features. This can cause commands that should be passwordless to incorrectly ask for a password.

The following script safely corrects the order of rules in the `/etc/sudoers` file to ensure that specific exceptions are processed correctly. The script will only make changes if it detects the incorrect order.

```bash
curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/fix-sudoers-order.sh | sudo bash
```

### 7.3. Optimize Boot Time
To prevent a long boot delay while the system waits for a network connection, we will disable the "wait-online" service.
```bash
# Disable the network wait service to prevent long boot delays
sudo systemctl disable systemd-networkd-wait-online.service

# Create an override to make the MOTD script wait for a default route
sudo mkdir -p /etc/systemd/system/update_motd.service.d
cat <<'EOT' | sudo tee /etc/systemd/system/update_motd.service.d/wait-for-ip.conf
[Service]
ExecStartPre=/bin/sh -c "while [ -z \"$(ip route show default)\" ]; do sleep 0.5; done"
EOT
```

### 7.4. Create the Repair Script
The default behavior for Arch Linux is to leave the /boot filesystem in an unclean state if the computer is not shutdown cleanly. This is usually safe, but I've found that it can create a race condition when bringing up our private network. That, and users are likely to unplug these devices without shutting them down first. To protect against these issues, we'll add a workaround script that keeps the /boot filesystem (which is only changed during software updates) clean.

This script is safe to run both automatically at boot and manually on a live system.
```bash
curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/check-and-repair-boot.sh
sudo install -m 0755 check-and-repair-boot.sh /usr/local/sbin/
rm check-and-repair-boot.sh
```

### 7.5. Create the `systemd` Service File and enable the service
```bash
cat <<'EOT' | sudo tee /etc/systemd/system/boot-repair.service
[Unit]
Description=Check and repair /boot filesystem before other services
DefaultDependencies=no
Conflicts=shutdown.target
Before=local-fs.target network-pre.target shutdown.target

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/check-and-repair-boot.sh
RemainAfterExit=yes

[Install]
WantedBy=local-fs.target
EOT
sudo systemctl daemon-reload
sudo systemctl --now enable boot-repair.service
sleep 5
journalctl -b -u boot-repair.service
```

### 7.6. Minimize Disk I/O
Change `#Storage=auto` to `Storage=volatile` in `/etc/systemd/journald.conf`
```bash
sudo sed -i 's/^#Storage=auto/Storage=volatile/' /etc/systemd/journald.conf
```

### 7.7. Reboot
Reboot (Target first, then Host) to update shadow service state:
```bash
sudo sync && sudo reboot
```

---

## 8. Diretta Software Installation & Configuration

### 8.1. On the Diretta Target

1.  Connect your USB DAC to one of the black USB 2.0 ports on the **Diretta Target** and ensure the DAC is powered on.
2.  SSH to the Target: `ssh diretta-target`.
3.  Configure Compatible Compiler Toolchain
    ```bash
    curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/setup_diretta_compiler.sh | sudo bash
    ```
4.  Run `menu`.
5.  Select **AUDIO CONFIGURATION menu**.
6.  Select **DIRETTA target installation/configuration**. You will see the following menu:
    ```text
    What do you want to do?

    1) Install/update last version
    2) Enable/Disable Diretta Target
    3) Configure Audio card
    4) Edit configuration
    5) Copy and edit new default configuration
    6) License
    7) Diretta Target log
    8) Exit

    ?
    ```
7.  You should perform these actions in sequence:
    * Choose **1) Install/update** to install the software (say "Y" to all prompts.)
    * Choose **2) Enable/Disable Diretta Target** and enable it.
    * Choose **3) Configure Audio card**. The system will list your available audio devices. Enter the card number corresponding to your USB DAC.
        ```text
        ?3
        This option will set DIRETTA target to use a specific card
        Your available cards are:

        card 0: AUDIO [SMSL USB AUDIO], device 0: USB Audio [USB Audio]

        Please type the card number (0,1,2...) you want to use:
        ?0
        ```
    * Choose **4) Edit configuration**. Change `AlsaLatency=10` to `AlsaLatency=40` on either board. The stock value is too low; 40 gives the DAC four 10 ms periods, which is a whole number of samples at every standard PCM rate. Also set `VolumeCtl=enable`. If your DAC has a hardware volume control, as many ESS-based DACs do, this lets your media player use it, provided the player supports that; on other DACs it does nothing.
    * Choose **6) License**. The system will play hi-res (greater than 48 kHz PCM audio) for 6 minutes in trial mode. Follow the on-screen link and instructions to purchase and apply your full license for hi-res support. This requires the internet access we configured in step 5.
    The example below is from an unlicensed Target. Once the license is applied, the word `valid` appears in place of the link.
        ```text
        Without license DIRETTA Target will work for 6 min.
        If you see a link, you can use it to purchase a license
        If you see instead the word 'valid' the license has been correctly applied
        Please wait a few seconds...

        end0 88:a2:9e:8b:03:83 https://license.diretta.link/app-buy?hash=20f451f1f2561589ef8b28d7f30edf7afd99c7cdab3cccd404bac1c7fc508a19&vender=Audlinux&mac=88a29e8b0383


        The license will be applied at the next DIRETTA target start
        Press any key to continue
        ```
    * Choose **8) Exit**. Follow prompts to get back to the terminal

### 8.2. On the Diretta Host

1.  SSH to the Host: `ssh diretta-host`.

2.  Configure Compatible Compiler Toolchain
    ```bash
    curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/setup_diretta_compiler.sh | sudo bash
    ```

3.  Run `menu`.

4.  Select **AUDIO CONFIGURATION menu**.

5.  Select **DIRETTA host installation/configuration**. You will see the following menu:
    ```text
    What do you want to do?

    1) Install/update last version
    2) Enable/Disable Diretta daemon
    3) Set Ethernet interface
    4) Edit configuration
    5) Copy and edit new default configuration
    6) Diretta log
    7) Exit

    ?
    ```

6.  You should perform these actions in sequence:
    * Choose **1) Install/update** to install the software. (say "Y" to all prompts.) *(Note: you may see `error: package 'lld' was not found. Don't worry, that will be corrected automatically by the installation)*
    * Choose **2) Enable/Disable Diretta daemon** and enable it.
    * Choose **3) Set Ethernet interface**. It is critical to select `end0`, the interface for the point-to-point link.
        ```text
        ?3
        Your available Ethernet interfaces are: end0  enu1
        Please type the name of your preferred interface:
        end0
        ```
    * Choose **4) Edit configuration** only if you need to make advanced changes. The previous steps should be sufficient; however, here are some tuned settings you may wish to try:
        ```text
        TargetProfileLimitTime=0
        InfoCycle=80000
        FlexCycle=disable
        CycleTime=800
        Debug=stdout
        periodSizeMin=2048
        syncBufferCount=8
        ```

    * If you just want to install the tuned parameters above, you can use this command block:
        ```bash
        cat <<'EOT' | sudo tee /opt/diretta-alsa/setting.inf
        [global]
        Interface=end0
        Broadcast=disable
        ScanOnlineStop=enable
        ScanInterval=
        TargetProfileLimitTime=0
        ThredMode=1
        InfoCycle=80000
        FlexCycle=disable
        CycleTime=800
        CyclePrio=0
        CycleMinTime=
        Debug=stdout
        DebugTarget=disable
        periodMax=64
        periodMin=16
        periodSizeMax=38400
        periodSizeMin=2048
        syncBufferCount=8
        alsaUnderrun=enable
        alsaUnderrunSleep=0
        alsaUnderrunClear=disable
        unInitMemDet=disable
        CpuSend=
        CpuOther=
        LatencyBuffer=0
        disConnectDelay=enable
        disConnectWorkaround=disable
        singleMode=
        EOT
        ```
    * Choose **7) Exit**. Follow prompts to get back to the terminal

7.  Create an override to make the Diretta service auto-restart on failure
    ```bash
    sudo mkdir -p /etc/systemd/system/diretta_alsa.service.d
    cat <<'EOT' | sudo tee /etc/systemd/system/diretta_alsa.service.d/restart.conf
    [Service]
    Restart=on-failure
    RestartSec=5
    EOT
    ```

8.  Restart Diretta on both computers so that the settings above take effect. On the Diretta Target:
    ```bash
    sudo systemctl restart diretta_alsa_target.service
    ```
    Then on the Diretta Host:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl restart diretta_alsa.service
    ```

> ---
> ### ✅ Checkpoint: Verify Your Core System
>
> Your core Diretta system should now be fully functional. To verify all services and connections, please proceed to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on both the Host and the Target.
>
> ---

---

## 9. Roon Integration Option

**Objective:** If you are a Roon Subscriber, this section is for you. You'll follow these steps to install Roon Bridge, enable your new Diretta Zone, and play music from Roon.

1.  Run `menu` on the Host if you exited back to the terminal after the previous step, otherwise go to the **Main menu**.

2.  **Install Roon Bridge (on Host):** If you use Roon, perform the following steps on the **Diretta Host**:
    * Run `menu`.
    * Select **INSTALL/UPDATE menu**.
    * Select **INSTALL/UPDATE Roonbridge**.
    * The installation will proceed. The installation may take a minute or two.

3.  **Enable Roon Bridge (on the Host):**
    * Select **Audio menu** from the Main menu
    * Select **SHOW audio service**
    * If you don't see **roonbridge** under enabled services, select **ROONBRIDGE enable/disable**
    * If you have already completed [Appendix 6](#19-appendix-6-optional-realtime-performance-tuning), enabling Roon Bridge can turn the legacy `rtapp` timer back on. Exit to the terminal and turn it off again:
      ```bash
      sudo systemctl disable --now rtapp.timer
      ```

4.  **Reboot Both Devices:** For a clean start, reboot both the Target and Host, in that order:
    ```bash
    sudo sync && sudo reboot
    ```

5.  **Configure Roon:**
    * Open Roon on your control device.
    * Go to `Settings` -> `Audio`.
    * Under `diretta-host`, you should see your device. The name will be based on your DAC.
    * Click `Enable`, give it a name, and you are ready to play music!

Your dedicated Diretta link is now fully configured for pristine, isolated audio playback.
**Note:** The "Limited" zone for Diretta Target testing will disappear from Roon after six minutes of hi-res music playback. This is normal. At that point, you'll need to purchase a license for the Diretta Target. Cost is currently €100 and it can take up to 48 hours for activation to complete. You will receive two emails from the Diretta team. The first is your receipt; the second, your activation notification. Once you receive the activation email, restart your Target computer to pick up the activation.

> ---
> ### ✅ Checkpoint: Verify Roon Integration
>
> Select your new Diretta zone in the Roon control app and play some music.
>
> Now is a good time to return to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on both the Host and the Target to verify the configuration.
>
> ---

---

## 10. UPnP Integration Option

**Objective:** Enable UPnP/DLNA media rendering capabilities on the Diretta Host using MPD (Music Player Daemon) and UPMPDCLI, allowing compatibility with upstream control points and players such as Audirvāna, JRiver Media Center, mconnect, or BubbleUPnP.

This configuration permits the Diretta Host to receive standard UPnP network streams and route them cleanly into the synchronized Diretta ALSA driver layer for transmission across the point-to-point link to the Target.

> ---
> ### ⚠️ Topology Note: Perform on the Host Only
>
> All installation and configuration steps detailed in this section must be executed exclusively on the **Diretta Host**. The Diretta Target remains a minimalist protocol endpoint and requires no adjustments for UPnP playback.
>
> ---

### Step 1: Install and Enable MPD and UPMPDCLI

1. Establish an SSH connection and log into the **Diretta Host**.
2. Launch the AudioLinux configuration tool by running:
   ```bash
   menu
   ```
3. Navigate to the **INSTALL/UPDATE menu**.
4. Select **INSTALL/UPDATE MPD** and let the installation script complete.
5. Return to the update screen and select **INSTALL/UPDATE UPMPDCLI**, allowing the setup to finish.
6. Exit back to the **Main menu**, select the **Audio menu**, and enter **SHOW audio service**.
7. Confirm that both **mpd** and **upmpdcli** are active. If either service is missing from the enabled group, select **MPD enable/disable** or **UPMPDCLI enable/disable** respectively to activate them.
8. Exit the menu system to return to the terminal shell.
9. If you have already completed [Appendix 6](#19-appendix-6-optional-realtime-performance-tuning), enabling these services can turn the legacy `rtapp` timer back on. Turn it off again, then reboot the Host, because turning the timer off doesn't undo the priorities it has already changed:
   ```bash
   sudo systemctl disable --now rtapp.timer
   sudo sync && sudo reboot
   ```

### Step 2: Configure MPD Audio Output

To direct the decoded audio stream from MPD into the Diretta transport pipeline, append the custom ALSA output parameters to the bottom of the MPD configuration file:

```bash
if grep -q 'Custom Diretta ALSA Audio Output' /etc/mpd.conf; then
  echo "Diretta ALSA Audio Output already configured"
else
  cat <<'EOT' | sudo tee -a /etc/mpd.conf

# === Custom Diretta ALSA Audio Output ===
audio_output {
    type "alsa"
    name "Diretta"
    device "hw:0,0"
    auto_resample "no"
    auto_format "no"
    dop "yes"
}
EOT

fi
```

### Step 3: Configure UPMPDCLI Renderer and Network Parameters

Update the UPMPDCLI configuration parameters to define the correct upstream network interface configuration and assign a friendly identifier for discovery by your control applications:

```bash
# 1. Dynamically discover the active LAN uplink interface (guaranteeing a single interface name)
UPNP_IFACE=$(ip route show default | awk '{print $5}' | head -n 1)

# 2. Verify an interface was found before making changes
if [ -n "$UPNP_IFACE" ]; then
    echo "Found active UPnP uplink interface: $UPNP_IFACE"
    if ! grep -q "# === Custom UPnP Network & Renderer Parameters ===" /etc/upmpdcli.conf; then
        echo "Applying custom UPnP configuration..."
        cat <<EOT | sudo tee -a /etc/upmpdcli.conf

# === Custom UPnP Network & Renderer Parameters ===

# Network interface(s) to use for UPnP (Dynamically Discovered)
upnpiface = ${UPNP_IFACE}

# Media Renderer parameters
# "Friendly Name" for the Media Renderer.
friendlyname = UpMpd-%h

# Specific friendly name for the UPnP/AV Media Renderer.
avfriendlyname = Diretta
EOT
    else
        echo "Configuration already exists in /etc/upmpdcli.conf. Updating interface name if changed..."
        sudo sed -i "s/^upnpiface[[:space:]]*=[[:space:]]*.*/upnpiface = ${UPNP_IFACE}/" /etc/upmpdcli.conf
    fi
else
    echo "ERROR: Could not programmatically determine the uplink interface." >&2
fi
```

### Step 4: Restart Services

Execute a systemd reload and restart both background daemons to force the system to initialize your configuration overrides:

```bash
sudo systemctl daemon-reload
sudo systemctl restart mpd
sudo systemctl restart upmpdcli
```

> ---
> ### ✅ Checkpoint: Verify UPnP Operation
>
> Open your chosen UPnP/DLNA controller platform on a network-connected remote device. Your system should discover the endpoint, displaying **DIRETTA** as an active, selectable playback zone.
>
> If you have UPnP installed and enabled, now is a good time to return to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on both the Host and the Target.
>
> ---

---

## 11. NAA Integration Option

**Objective:** Enable the Signalyst HQPlayer NAA (Network Audio Adapter) protocol on the Diretta Host.

---

## 12. LMS Integration Option

**Objective:** Enable the SlimProto streaming protocol for integration with Lyrion Media Server on the Diretta Host

Squeezelite is a small player that connects to your Lyrion Media Server (LMS) and plays through the Diretta ALSA driver to the Target. You need an LMS server already running elsewhere on your network.

> ---
> ### ⚠️ Topology Note: Perform on the Host Only
>
> Complete every step in this section on the **Diretta Host**. The Diretta Target needs no changes for LMS playback.
>
> ---

### Step 1: Install Squeezelite

1. Log in to the **Diretta Host** using SSH and run:
   ```bash
   menu
   ```
2. Select **INSTALL/UPDATE menu**.
3. Select **INSTALL/UPDATE Squeezelite**. This may take a few minutes.
4. Exit the menu system to return to the terminal.

### Step 2: Configure Squeezelite

1. Set the IP address of your LMS server and the name you want the player to have. Change both values to suit your system before you run these commands:
   ```bash
   LMS_IP="192.168.1.50"
   PLAYER_NAME="Diretta"
   ```

2. In the same terminal session, write the configuration file. Your original file is saved as `/etc/squeezelite.conf.orig`:
   ```bash
   [ -f /etc/squeezelite.conf.orig ] || sudo cp /etc/squeezelite.conf /etc/squeezelite.conf.orig
   cat <<EOT | sudo tee /etc/squeezelite.conf
   OPTIONS="-C 5"
   NAME="-n '${PLAYER_NAME}'"
   MAC=""
   PRIORITY=""
   MAX_RATE=""
   AUDIO_DEV="-o hw:0,0"
   BUFFER=""
   CODEC="-D :u32be"
   ALSA_PARAMS="-a 100:32::0"
   VOLUME=""
   LOG_FILE="-f /var/log/squeezelite.log"
   LOG_LEVEL="-d output=info"
   UPSAMPLE=""
   DOP=""
   VISULIZER=""
   SERVER_IP="-s ${LMS_IP}"
   EOT
   ```

What the main settings do:

| Setting | Purpose |
| :--- | :--- |
| `-o hw:0,0` | Plays directly to the Diretta sound card. |
| `-a 100:32::0` | Uses buffer settings that work with the Diretta driver. Squeezelite's own defaults do not. |
| `-D :u32be` | Sends DSD in its native format. If your DAC doesn't support native DSD, use `CODEC=""`. |
| `-C 5` | Releases the sound card 5 seconds after playback stops. |

### Step 3: Restart Squeezelite Automatically

After a reboot, Squeezelite can start before the Diretta sound card is ready. It then exits and, by default, stays off until someone starts it by hand. This file tells the system to keep trying every 3 seconds:

```bash
sudo mkdir -p /etc/systemd/system/squeezelite.service.d
cat <<'EOT' | sudo tee /etc/systemd/system/squeezelite.service.d/restart.conf
[Unit]
After=diretta_alsa.service
StartLimitIntervalSec=0

[Service]
Restart=on-failure
RestartSec=3
EOT
sudo systemctl daemon-reload
```

### Step 4: Enable Squeezelite and Reboot

1. Check whether Squeezelite is already enabled:
   ```bash
   systemctl is-enabled squeezelite
   ```
2. If the answer isn't `enabled`, run `menu`, select **Audio menu**, then **SQUEEZELITE enable/disable**. This entry is a toggle, so select it only once. Then exit to the terminal.
3. If you have already completed [Appendix 6](#19-appendix-6-optional-realtime-performance-tuning), enabling Squeezelite can turn the legacy `rtapp` timer back on. Turn it off again:
   ```bash
   sudo systemctl disable --now rtapp.timer
   ```
4. Reboot the Host:
   ```bash
   sudo sync && sudo reboot
   ```

> ---
> ### ✅ Checkpoint: Verify LMS Operation
>
> Wait about a minute after the reboot, then open LMS. Your player should appear in the list under the name you chose. Select it and play some music. For bit-perfect playback, set the player's volume control in LMS to a fixed 100% output level.
>
> If the player doesn't appear, check that Squeezelite is running and look at its log:
> ```bash
> systemctl status squeezelite --no-pager
> tail -20 /var/log/squeezelite.log
> ```
>
> Now is a good time to return to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on both the Host and the Target.
>
> ---

---

## 13. AES Integration Option

**Objective:** Enable the AES67 low-latency streaming protocol for compatibility with REVENNA and Dante Audio services on the Diretta Host

---

## 14. Appendix 1: Optional Argon ONE Fan Control
If you decided to use an Argon ONE case for your Raspberry Pi, the default installer script assumes you're running a Debian O/S. However Audiolinux is based on Arch Linux, so you'll have to follow these steps instead.

If you are using Argon ONE cases for both Diretta Host and Target, you'll need to perform these steps on both computers.

### Step 1: Skip the `argon1.sh` script in the manual
The manual says to download the argon1.sh script from download.argon40.com and pipe it to `bash`. This won't work on Audiolinux since the script assumes a Debian-based O/S, so skip this step and follow the steps below instead.

### Step 2: Configure your system:
These commands will enable the I2C interface and add the specific `dtoverlay` for the Argon ONE case. The script first attempts to uncomment the `i2c_arm` parameter if it's commented out and then adds the `argonone` overlay if it's missing, preventing errors and duplicate entries.
```bash
BOOT_CONFIG="/boot/config.txt"
I2C_PARAM="dtparam=i2c_arm=on"

# --- Enable I2C by uncommenting the line if it exists ---
if grep -q -F "#$I2C_PARAM" "$BOOT_CONFIG"; then
  echo "Enabling I2C parameter..."
  sudo sed -i -e "s/^#\($I2C_PARAM\)/\1/" "$BOOT_CONFIG"
fi
```

### Step 3: Configure `udev` permissions
```bash
cat <<'EOT' | sudo tee /etc/udev/rules.d/99-i2c.rules
KERNEL=="i2c-[0-9]*", MODE="0666"
EOT
```

### Step 4: Install the Argon One Package
```bash
yay -S argonone-c-git
```

`yay` asks which packages to clean build, which diffs to show, and whether to proceed. Press `Enter` each time to accept the default.

**Note:** If the above command fails with compiler errors, you can try this manual procedure to fix and install the package:
```bash
# Clone the package repository
git clone https://aur.archlinux.org/argonone-c-git.git
cd argonone-c-git

# Download source code without building
makepkg -o

# Apply patch to fix compilation error with GCC 14+
sed -i 's/_timer_thread()/_timer_thread(void *args)/g' src/argonone-c-git/src/event_timer.c

# Compile and install using the patched source
makepkg -e -i --noconfirm

# Clean up
cd ..
rm -rf argonone-c-git
```

### Step 5: Switch Argon ONE case from hardware to software control
```bash
sudo pacman -S --noconfirm --needed i2c-tools libgpiod
```

```bash
# Create systemd overrides to switch the case to software mode on boot
sudo mkdir -pv /etc/systemd/system/argononed.service.d
cat <<'EOT'| sudo tee /etc/systemd/system/argononed.service.d/software-mode.conf
[Service]
ExecStartPre=/bin/sh -c "while [ ! -e /dev/i2c-1 ]; do sleep 0.1; done && /usr/bin/i2cset -y 1 0x1a 0"
EOT

cat <<'EOT'| sudo tee /etc/systemd/system/argononed.service.d/override.conf
[Unit]
After=multi-user.target
EOT
```

### Step 6: Enable the Service
```bash
# Reload the systemd manager to read the new configuration
sudo systemctl daemon-reload

# Enable the service to start on boot
sudo systemctl enable argononed.service
```

### Step 7: Reboot
Finally, reboot your Raspberry Pi for all changes to take effect (Target first, then Host):
```bash
sudo sync && sudo reboot
```

Now, the fan will be controlled by the daemon, and the power button will have full functionality.

### Step 8: Verify the service
```bash
systemctl status argononed.service
journalctl -u argononed.service -b
```

### Step 9: Review Fan Mode and Settings:
To see the current configuration values, run the following command:
```bash
sudo argonone-cli --decode
```

To adjust those values, you must create a config file. Use these values to start:
```bash
cat <<'EOT' | sudo tee /etc/argononed.conf
temp0=55
fan0=0
temp1=60
fan1=50
temp2=65
fan2=100
hysteresis=3
EOT
```

Restart the service to pick up the new configuration values:
```bash
sudo systemctl restart argononed.service
echo ""
echo "Updated fan values:"
sleep 5
sudo argonone-cli --decode
```

Now, feel free to adjust the values as needed, following the steps above.

---

## 15. Appendix 2: Optional IR Remote Control

This guide provides instructions for installing and configuring an IR remote to control Roon. The setup is divided into two parts.

  * **Part 1** covers the hardware-specific setup. You will choose **one** of the two appendices depending on whether you are using the Flirc USB receiver or the Argon One case's built-in receiver.
  * **Part 2** covers the software setup for the `roon-ir-remote` control script, which is identical for both hardware options.

**Note:** You will _only_ perform these steps on the Diretta Host. The Target should not be used for relaying IR remote control commands to Roon Server.

---

### **Part 1: IR Receiver Hardware Setup**

*Follow the appendix for the hardware you are using.*

#### **Option 1: Flirc USB IR Receiver Setup**

1.  **Purchase and Program the Flirc Device:**
    You'll need the Flirc USB IR Receiver, which can be purchased from their website: [https://flirc.tv/products/flirc-usb-receiver](https://flirc.tv/products/flirc-usb-receiver)

    The Flirc device must be programmed on a desktop computer using the Flirc GUI software.

      * Plug the Flirc into your desktop computer and open the Flirc GUI.
      * Go to `Controllers` and select `Full Keyboard`.
      * Program the keys needed for the script (e.g., KEY_UP, KEY_DOWN, KEY_ENTER, etc.) by clicking the key in the GUI and then pressing the corresponding button on your physical remote.
      * Once programmed, plug the Flirc into the **Diretta Host**.

2.  **Test the Flirc Device:**
    Verify that the Raspberry Pi recognizes the Flirc as a keyboard.

    ```bash
    sudo pacman -S --noconfirm evtest
    sudo evtest
    ```

    Select the "Flirc" device from the menu. When you press buttons on your remote, you should see keyboard events printed to the screen.

3.  Skip to [Part 2: Control Script Software Setup](#part-2-control-script-software-setup)

---

#### **Option 2: Argon One IR Remote Setup**

1.  **Enable the IR Receiver Hardware:**
    You must enable the hardware overlay for the Argon One case's IR receiver.

      * This command will safely add the required hardware overlay to your `/boot/config.txt` file, first checking to ensure it isn't added more than once.
        ```bash
        BOOT_CONFIG="/boot/config.txt"
        IR_CONFIG="dtoverlay=gpio-ir,gpio_pin=23"

        # Add IR remote overlay if it's not already there
        if ! sed 's/#.*//' $BOOT_CONFIG | grep -q -F "$IR_CONFIG"; then
          echo "Enabling Argon One IR Receiver..."
          sudo sed -i "/# Uncomment this to enable infrared communication./a $IR_CONFIG" /boot/config.txt
        else
          echo "Argon One IR Receiver already enabled."
        fi
        ```
      * A reboot is required for the hardware change to take effect.
        ```bash
        sudo sync && sudo reboot
        ```

2.  **Install IR Tools and Enable Protocols:**
    Install `ir-keytable`
    ```bash
    sudo pacman -S --noconfirm v4l-utils
    ```

3.  **Capture Button Scancodes:**
     Enable all kernel protocols so it can decode signals from your remote.Run the test tool to see the unique scancode for each remote button.
    ```bash
    sudo ir-keytable -p all
    sudo ir-keytable -t
    ```

    Press each button you want to use and note its scancode from the `MSC_SCAN` event output (e.g., `value ca`). Press `Ctrl+C` when done.

4.  **Create the Keymap File:**
    This file maps the scancodes to standard key names.

      * Create a new keymap file:
        ```bash
        cat <<'EOT' | sudo tee /etc/rc_keymaps/argon.toml
        # /etc/rc_keymaps/argon.toml
        [[protocols]]
        name = "argon_remote"
        protocol = "nec"
        [protocols.scancodes]
        0xca = "KEY_UP"
        0xd2 = "KEY_DOWN"
        0x99 = "KEY_LEFT"
        0xc1 = "KEY_RIGHT"
        0xce = "KEY_ENTER"
        0x90 = "KEY_ESC"
        0x80 = "KEY_VOLUMEUP"
        0x81 = "KEY_VOLUMEDOWN"
        0xcb = "KEY_MUTE"
        EOT
        ```
      * If the scan codes in the example file above don't match the ones you recorded, edit the file (`sudo nano /etc/rc_keymaps/argon.toml`) and change them to match.

5.  **Create a `systemd` Service to Load the Keymap:**
    This service will load your keymap automatically on boot.

    Create a new service file and enable the service:
    ```bash
    cat <<'EOT' | sudo tee /etc/systemd/system/ir-keymap.service
    [Unit]
    Description=Load custom IR keymap
    After=multi-user.target

    [Service]
    Type=oneshot
    RemainAfterExit=yes
    ExecStart=/usr/bin/ir-keytable -c -p nec -w /etc/rc_keymaps/argon.toml

    [Install]
    WantedBy=multi-user.target
    EOT
    sudo systemctl enable --now ir-keymap.service
    ```

6.  **Test the Input Device:**
    Verify the system is receiving keyboard events from the IR remote.

    ```bash
    sudo pacman -S --noconfirm evtest
    sudo evtest
    ```

    Select the `gpio_ir_recv` device. When you press buttons on the remote, you should see the corresponding key events.
    Type `CTRL-C` when you are finished testing.

---

### **Part 2: Control Script Software Setup**

*After setting up your hardware in Part 1, follow these steps to install and configure the Python control script.*

### **Step 1: Add `audiolinux` to the `input` group**
This is needed so that the `audiolinux` account has access to events from the remote control receiver.
```bash
sudo usermod --append --groups input audiolinux
```
Logout and log back in for this change to take effect. You can verify with this command:
```bash
echo ""
echo ""
echo "Checking your group memberships:"
echo "\$ groups"
groups
echo ""
echo "Above, you should see:"
echo "audiolinux realtime video input audio wheel"
```

---

### **Step 2: Install Python via `pyenv`**

Install `pyenv` and the latest stable version of Python.

```bash
# Install build dependencies
sudo pacman -Syu --noconfirm
sudo pacman -S --noconfirm --needed base-devel git zlib bzip2 xz expat libffi openssl ncurses readline util-linux db gdbm sqlite vim jq

# Install pyenv only if it's not already installed
if [ ! -d "$HOME/.pyenv" ]; then
  echo "--- Installing pyenv ---"
  curl -fsSL https://pyenv.run | bash
else
  echo "--- pyenv is already installed. Skipping installation. ---"
fi

# Configure shell for pyenv
if grep -q 'pyenv init' ~/.bashrc; then
  :
else
  cat <<'EOT'>> ~/.bashrc

export PYENV_ROOT="$HOME/.pyenv"
[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"
eval "$(pyenv init - bash)"
eval "$(pyenv virtualenv-init -)"
EOT
fi

# Source the file to make pyenv available in the current shell
. ~/.bashrc

# Install and set the latest Python version only if it's not already installed
PYVER=$(pyenv install --list | grep -E '^\s{2}3\.[0-9]+\.[0-9]+$' | tail -n 1 | tr -d ' ')

if ! pyenv versions --bare | grep -q "^${PYVER}$"; then
    # Get total memory in MB
    TOTAL_MEM=$(awk '/^MemTotal:/ {print int($2/1024)}' /proc/meminfo)

    if [ "$TOTAL_MEM" -lt 1900 ]; then
        echo "--- Physical RAM is ${TOTAL_MEM}MB. Limiting to 1 core to prevent lockup. ---"
        export MAKE_OPTS="-j1"
        export MAKEFLAGS="-j1"
        mkdir -p "$HOME/pyenv_build_scratch"
        export TMPDIR="$HOME/pyenv_build_scratch"
    else
        echo "--- Physical RAM is ${TOTAL_MEM}MB. Proceeding with parallel build. ---"
    fi

    echo "--- Installing Python ${PYVER}. This will take several minutes... ---"
    pyenv install "$PYVER"
    [ -n "$TMPDIR" ] && [ -d "$TMPDIR" ] && rm -rf "$TMPDIR"
else
    echo "--- Python ${PYVER} is already installed. ---"
fi

pyenv global "$PYVER"
```

**Note:** It's normal for the `Installing Python-3.15.2...` part to take ~10 minutes as it compiles Python from source. Don't give up! Feel free to relax to some beautiful music using your new Diretta system while you wait. It should be available while Python is installing on the Host.

---

### **Step 3: Download `roon-ir-remote` Software Repo**

Clone the script repository, or update it if you already have a copy.

```bash
cd
# Clone the repo if it doesn't exist, otherwise update it
if [ ! -d "roon-ir-remote" ]; then
  git clone https://github.com/dsnyder0pc/roon-ir-remote.git
else
  (cd roon-ir-remote && git pull)
fi
```

---

### **Step 4: Create the Roon Environment Config File**

Configure the script with your Roon details. **Note:** The `event_mapping` codes must match the key names you defined in your hardware setup (`KEY_ENTER`, `KEY_VOLUMEUP`, etc.).

```bash
bash <<'EOF'
# --- Start of Script ---

# Get Roon Zone and store it in a variable
echo "Enter the name of your Roon zone."
echo "IMPORTANT: This must match the zone name in the Roon app exactly (case-sensitive)."
# This line is the fix: < /dev/tty tells read to use the terminal
read -rp "Enter your Roon Zone name: " MY_ROON_ZONE < /dev/tty

# Detect if Flirc/Keyboard mapping is needed
if [ -f "/etc/systemd/system/ir-keymap.service" ]; then
    VOL_UP_CODE="KEY_VOLUMEUP"
    VOL_DOWN_CODE="KEY_VOLUMEDOWN"
    echo "--- Standard IR receiver detected. Using KEY_VOLUMEUP/DOWN. ---"
else
    VOL_UP_CODE="KEY_UP"
    VOL_DOWN_CODE="KEY_DOWN"
    echo "--- Flirc/HID adapter detected. Using KEY_UP/DOWN for volume. ---"
fi

# Ensure the target directory exists
mkdir -p roon-ir-remote

# Create the configuration file using a Here Document
# The variable will now be correctly substituted
cat <<EOD > roon-ir-remote/app_info.json
{
  "roon": {
    "app_info": {
      "extension_id": "com.smangels.roon-ir-remote",
      "display_name": "Roon IR Remote",
      "display_version": "1.1.0",
      "publisher": "dsnyder",
      "email": "dsnyder0cnn@gmail.com",
      "website": "https://github.com/dsnyder0pc/roon-ir-remote"
    },
    "zone": {
      "name": "${MY_ROON_ZONE}"
    },
    "event_mapping": {
      "codes": {
        "play_pause": "KEY_ENTER",
        "stop": "KEY_ESC",
        "skip": "KEY_RIGHT",
        "prev": "KEY_LEFT",
        "vol_up": "${VOL_UP_CODE}",
        "vol_down": "${VOL_DOWN_CODE}",
        "mute": "KEY_MUTE"
      }
    }
  }
}
EOD

echo ""
echo "✅ Configuration file 'roon-ir-remote/app_info.json' created successfully."

# --- End of Script ---
EOF
```

---

### **Step 5: Prepare and Test `roon-ir-remote`**

Install the script's dependencies into a virtual environment and run it for the first time.

```bash
cd ~/roon-ir-remote
# Create the virtual environment only if it doesn't already exist
if ! pyenv versions --bare | grep -q "^roon-ir-remote$"; then
  echo "--- Creating 'roon-ir-remote' virtual environment ---"
  pyenv virtualenv roon-ir-remote
else
  echo "--- 'roon-ir-remote' virtual environment already exists ---"
fi
pyenv activate roon-ir-remote
pip3 install --upgrade pip
pip3 install -r requirements.txt

python roon_remote.py
```

The first time you run the script, you must **authorize the extension in Roon** by going to `Settings` -> `Extensions`.

With music playing in your new Diretta Roon zone, point your IR remote control directly at the Diretta Host computer and press the Play/Pause button (may be the center button in the 5-way controller). Also try Next and Previous. If these are not working, check your terminal window for any error messages.  Once you are finished testing, type `CTRL-C` to exit.

---

### **Step 6: Create a `systemd` Service**

Create a service to run the script automatically in the background. It is tied to Roon Bridge, so the remote starts, stops and restarts along with it, and is skipped entirely on a Host where Roon Bridge is not installed.

```bash
cat <<EOT | sudo tee /etc/systemd/system/roon-ir-remote.service
[Unit]
Description=Roon IR Remote Service
After=network-online.target roonbridge.service
Wants=network-online.target
# Roon Bridge must be installed and running: the remote drives a Roon zone.
# Skipped cleanly when it is absent, and stopped whenever Roon Bridge stops.
ConditionPathExists=/opt/RoonBridge/VERSION
PartOf=roonbridge.service

[Service]
Type=simple
User=${LOGNAME}
Group=${LOGNAME}
WorkingDirectory=/home/${LOGNAME}/roon-ir-remote
# Skips the start (no failure) when Roon Bridge is installed but not running.
ExecCondition=/usr/bin/systemctl is-active --quiet roonbridge.service
# Skips the start (no failure) when no Flirc or Argon IR receiver is detected.
ExecCondition=/usr/bin/grep -qE "flirc Keyboard|gpio_ir_recv" /proc/bus/input/devices
ExecStart=/home/${LOGNAME}/.pyenv/versions/roon-ir-remote/bin/python /home/${LOGNAME}/roon-ir-remote/roon_remote.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOT

# Start the remote again whenever Roon Bridge comes up. PartOf= only propagates
# stops and restarts, and a Wants= aimed at a missing unit is harmless, so this
# drop-in is safe even on a Host where Roon Bridge is not installed yet.
sudo mkdir -p /etc/systemd/system/roonbridge.service.d
cat <<EOT | sudo tee /etc/systemd/system/roonbridge.service.d/10-roon-ir-remote.conf
[Unit]
Wants=roon-ir-remote.service
EOT

# Enable and start the service
sudo systemctl daemon-reload
sudo systemctl enable --now roon-ir-remote.service

# Check the status
sudo systemctl status roon-ir-remote.service
```

---

### **Step 7: Watch the logs for a bit:**
```bash
journalctl -b -u roon-ir-remote.service -f
```

Type `CTRL-C` once you're satisfied that things are working as expected.

---

### **Step 8: Install `set-roon-zone` script**
Good to have a script that you can use to update the Roon zone name later if needed. Here's how to install it:
```bash
curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/set-roon-zone
sudo install -m 0755 set-roon-zone /usr/local/bin/
rm set-roon-zone
```

To use it, simply login to the Diretta Host computer and type:
```bash
set-roon-zone
```
Follow the prompts to enter the new name for your Roon Zone. You may have to enter the root password to make the changes take effect.

**Note: A Better Way to Set the Zone**
While this script works perfectly, the recommended method for changing the Roon Zone is to use the AnCaolas Link System Control web application, detailed in [Appendix 4](#17-appendix-4-optional-system-control-web-ui). The web UI provides a dedicated page for viewing and editing the zone name from your phone or browser.

### **Step 9: Profit! 📈**

> ---
> ### ✅ Checkpoint: Verify Your IR Remote Setup
>
> Your IR Remote hardware and software should now be configured. To verify the setup, proceed to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on the Diretta Host.
>
> ---

Your IR remote should now control Roon. Enjoy!

---

## 16. Appendix 3: Optional Purist Mode
There is minimal network and background activity on the Diretta Target computer that is not related to music playback using the Diretta protocol. However, some users prefer to take extra steps to reduce the possibility of such activity. We are already on the extreme edge of audio performance, so why not?

---
> CRITICAL WARNING: For the Diretta Target ONLY
>
> The `purist-mode` script and all instructions in this appendix are designed exclusively for the Diretta Target.
>
> Do NOT install or run this script on the Diretta Host. Doing so will drop the Host's connection to your main network, making it unreachable and unable to communicate with your Roon Core or streaming services. This would render the entire system inoperable until you can gain console access (with a physical keyboard and monitor) to revert the changes.
---

### Step 1: Install the `purist-mode` script **(only on the Diretta Target computer)**
```bash
# If Purist Mode is already installed and active, turn it off so the download works
[ -x /usr/local/bin/purist-mode ] && purist-mode --revert

curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/purist-mode
sudo install -m 0755 purist-mode /usr/local/bin
rm purist-mode

# Script for showing Purist Mode status on login
cat <<'EOT' | sudo tee /etc/profile.d/purist-status.sh
#!/bin/sh
BACKUP_FILE="/etc/nsswitch.conf.purist-bak"

if [ -f "$BACKUP_FILE" ]; then
    echo -e '\n\e[1;32m✅ Purist Mode is ACTIVE.\e[0m System optimized for the highest sound quality.'
else
    echo -e '\n\e[1;33m⚠️ CAUTION: Purist Mode is DISABLED.\e[0m Background activity may impact sound quality.'
fi
EOT
```

To run it, simply login to the Diretta Target and type `purist-mode`:
```bash
purist-mode
```

For example:
```text
[audiolinux@diretta-target ~]$ purist-mode
This script requires sudo privileges. You may be prompted for a password.
🚀 Activating Purist Mode...
  -> Stopping time synchronization service (chronyd)...
  -> Disabling DNS lookups...
  -> Overriding gateway with high-priority blackhole route...

✅ Purist Mode is ACTIVE.
```

Listen for a while to see if you prefer the sound (or peace of mind).

---

### Step 2: Enable Purist Mode by Default

If you've decided that you prefer the sound with Purist Mode enabled, make it the default after each reboot.

```bash
echo ""
echo "- Disabling Purist Mode to ensure a clean state"
purist-mode --revert

echo ""
echo "- Creating the Service to Revert to Standard Mode on Every Boot"
cat <<'EOT' | sudo tee /etc/systemd/system/purist-mode-revert-on-boot.service
[Unit]
Description=Revert Purist Mode on Boot to Ensure Standard Operation
After=network-online.target
Wants=network-online.target
Before=purist-mode-auto.service

[Service]
Type=oneshot
ExecStart=/usr/local/bin/purist-mode --revert

[Install]
WantedBy=multi-user.target
EOT

echo ""
echo "- Creating the Delayed Auto-Activation Service"
cat <<'EOT' | sudo tee /etc/systemd/system/purist-mode-auto.service
[Unit]
Description=Activate Purist Mode once the Target clock is set
After=diretta-cache.service

[Service]
Type=oneshot
TimeoutStartSec=infinity
ExecStart=/bin/bash -c "until ping -c 1 -q 172.20.0.1 &>/dev/null; do sleep 2; done; chronyc waitsync 12 0.1 0 5 &>/dev/null; /usr/local/bin/purist-mode"

[Install]
WantedBy=multi-user.target
EOT

echo ""
echo "- Enabling the new services"
sudo systemctl daemon-reload
sudo systemctl enable purist-mode-revert-on-boot.service
sudo systemctl enable purist-mode-auto.service
```

**Note:** If you plan to continue with the other appendices, complete Step 3 below and then run `purist-mode-auto-disable` on the Target. Purist Mode turns off DNS, so later downloads on the Target would fail. Turn it back on with `purist-mode-auto-enable` when you have finished.

---

### Step 3: Install a wrapper around the `menu` command
Many functions in the AudioLinux require Internet access. To keep things working as expected, add a wrapper around the `menu` command that disables Purist mode while you are using the menu, enabling it again when you exit to the terminal.

```bash
if grep -q menu_wrapper ~/.bashrc; then
  :
else
  echo ""
  echo "Add a wrapper around the menu command"
  cat <<'EOT' | tee -a ~/.bashrc

# Custom wrapper for the AudioLinux menu to manage Purist Mode
menu_wrapper() {
  local was_active=false
  # Check the initial state of Purist Mode by looking for the backup file.
  if [ -f "/etc/nsswitch.conf.purist-bak" ]; then
    was_active=true
  fi

  # If Purist Mode was active, temporarily revert it for the menu.
  if [ "$was_active" = true ]; then
    echo "Checking credentials to manage Purist Mode..."
    sudo -v

    echo "Temporarily disabling Purist Mode to run menu..."
    purist-mode --revert > /dev/null 2>&1 # Revert quietly
  fi

  # Call the original menu command
  /usr/bin/menu

  # If Purist Mode was active before, re-enable it now.
  if [ "$was_active" = true ]; then
    echo "Re-activating Purist Mode..."
    purist-mode > /dev/null 2>&1 # Activate quietly
    echo "Purist Mode is active again."
  fi
}

# Alias the 'menu' command to our new wrapper function
alias menu='menu_wrapper'
# Aliases to manage the automatic Purist Mode service
alias purist-mode-auto-enable='echo "Enabling Purist Mode on boot..."; purist-mode; sudo systemctl enable purist-mode-auto.service'
alias purist-mode-auto-disable='echo "Disabling Purist Mode on boot..."; purist-mode --revert; sudo systemctl disable --now purist-mode-auto.service'
EOT
fi

source ~/.bashrc
```

---

### Understanding the Purist Mode States

The Purist Mode system is designed to be flexible, allowing you to control it manually or have it activate automatically after the system boots. It operates in two primary states:

  * **Disabled (Standard Mode):**
    This is the normal, fully functional state of the Diretta Target. The network gateway is active, all services (`chronyd`, `argononed`) are running, and the device operates without restrictions.

  * **Active (Purist Mode):**
    This is the optimized state for critical listening. The network gateway is dropped to prevent internet traffic, and non-essential background services (including the Argon ONE fan) are stopped to minimize all potential system interference.

These states are managed in two ways: **automatically** on boot and **manually** via the command line.

#### Automatic Control (On Boot)

The boot-up process is designed to be safe and predictable, with an optional automated switch to Purist Mode.

1.  **Mandatory Revert on Boot:** Regardless of the state it was in when shut down, the Diretta Target **always** boots into **Standard Mode** first. This is a critical feature that ensures essential services like network time synchronization can run correctly.

2.  **Optional Auto-Activation:** If you have enabled the automatic feature, the system will wait up to 60 seconds after booting and then automatically switch to **Purist Mode**. This provides a "set it and forget it" experience for users who always prefer listening in the optimized state.

#### Manual Control (Interactive Use)

You have full interactive control over the system at any time.

  * To **manually activate** Purist Mode for a listening session, login to the Diretta Target computer and run:

    ```bash
    purist-mode
    ```

  * To **manually disable** Purist Mode and return to standard operation, run:

    ```bash
    purist-mode --revert
    ```

  * To control the **automatic boot behavior**, use the convenience aliases on the Diretta Target:

    ```bash
    # This enables auto-activation after the clock is set on the next boot
    purist-mode-auto-enable

    # This disables the auto-activation on the next boot
    purist-mode-auto-disable
    ```

---

## 17. Appendix 4: Optional System Control Web UI

This appendix provides instructions for installing a simple web-based application on the Diretta Host. This application provides an easy-to-use interface, accessible from a phone or tablet, to manage key features of your Diretta system, including Purist Mode on the Target and Roon IR Remote integration settings on the Host.

> **CRITICAL WARNING: Perform these steps carefully.**
> This setup involves creating a new user and modifying security settings. Follow the instructions precisely to ensure the system remains secure and functional.

The setup is divided into two parts: first, we configure the **Diretta Target** to securely accept commands, and second, we install the web application on the **Diretta Host**. However, pay attention because we swap between hosts frequently.

---

### **Part 1: Diretta Target Configuration**

On the **Diretta Target**, we will create a new user with very limited permissions. This user will only be allowed to run the specific commands needed to manage Purist Mode.

1.  **SSH to the Diretta Target:**
    ```bash
    ssh diretta-target
    ```

2.  **Create a New User for the App:**
    This command creates a new user named `purist-app` and its home directory. A valid shell is required for non-interactive SSH commands to function.
    ```bash
    sudo useradd --create-home --shell /bin/bash purist-app
    ```

3.  **Create Secure Command Scripts:**
    We will create a set of small, dedicated scripts that are the *only* actions the web app is allowed to perform. This is a critical security step.
    ```bash
    # Script to get the current status, including license state
    cat <<'EOT' | sudo tee /usr/local/bin/pm-get-status
    #!/bin/bash
    IS_ACTIVE="false"
    IS_AUTO_ENABLED="false"
    LICENSE_LIMITED="false"

    # Check for Purist Mode
    if [ -f "/etc/nsswitch.conf.purist-bak" ]; then
      IS_ACTIVE="true"
    fi

    # Check if auto-start is enabled
    if systemctl is-enabled --quiet purist-mode-auto.service; then
      IS_AUTO_ENABLED="true"
    fi

    # Check the validated boot cache for an active evaluation link
    if [ ! -f /run/diretta/license.cache ] || grep -q "http" /run/diretta/license.cache; then
      LICENSE_LIMITED="true"
    fi

    # Report our MTU so the Host can flag a link whose two ends disagree
    MTU=$(cat /sys/class/net/end0/mtu 2>/dev/null || echo 0)

    # And Diretta's own MTU, which is the one that decides whether a cycle's
    # payload fits a single frame. Step 2 writes the two together so they
    # normally agree, but nothing enforces that afterwards, and when they drift
    # apart the Host would otherwise report a cycle half its true length.
    ETHER_MTU=$(awk -F= '/^EtherMTU=/ {print $2}' /opt/diretta-alsa-target/diretta_app_target_setting.inf 2>/dev/null)
    [ -n "$ETHER_MTU" ] || ETHER_MTU=0

    # Output all status flags as a single JSON object
    echo "{\"purist_mode_active\": $IS_ACTIVE, \"auto_start_enabled\": $IS_AUTO_ENABLED, \"license_needs_activation\": $LICENSE_LIMITED, \"mtu\": $MTU, \"ether_mtu\": $ETHER_MTU}"
    EOT

    # Script to toggle Purist Mode
    cat <<'EOT' | sudo tee /usr/local/bin/pm-toggle-mode
    #!/bin/bash
    if [[ "$1" == "--enforce" ]]; then
        # Absolute enforcement: If it's supposed to be active, re-run
        # the baseline script to clean up any resurrected default routes.
        if [ -f "/etc/nsswitch.conf.purist-bak" ]; then
            /usr/local/bin/purist-mode
        fi
    elif [ -f "/etc/nsswitch.conf.purist-bak" ]; then
        /usr/local/bin/purist-mode --revert
    else
        /usr/local/bin/purist-mode
    fi
    EOT

    # Script to toggle the auto-start service
    cat <<'EOT' | sudo tee /usr/local/bin/pm-toggle-auto
    #!/bin/bash
    if systemctl is-enabled --quiet purist-mode-auto.service; then
      systemctl disable --now purist-mode-auto.service
    else
      systemctl enable purist-mode-auto.service
    fi
    EOT

    # Create the script to restart the Diretta service
    cat <<'EOT' | sudo tee /usr/local/bin/pm-restart-target
    #!/bin/bash
    # Restarts the Diretta ALSA Target service.
    # This script is intended to be called via sudo by the purist-app user.
    /usr/bin/systemctl restart diretta_alsa_target.service
    EOT

    # Create the script to fetch the Diretta License URL
    cat <<'EOT' | sudo tee /usr/local/bin/pm-get-license-url
    #!/bin/bash

    # This script's only job is to read the cache file created at boot.
    readonly CACHE_FILE="/run/diretta/license.cache"

    if [ -s "$CACHE_FILE" ]; then
        # If the cache exists and has content, display it.
        cat "$CACHE_FILE"
    else
        # If not, print a helpful error to stderr and exit.
        echo "Error: License cache not found or is empty." >&2
        exit 1
    fi
    EOT

    # Create script to set the link speed
    cat <<'EOT' | sudo tee /usr/local/bin/pm-set-link
    #!/bin/bash
    # Profile script to enforce Target physical link boundaries
    # Refactored using explicit advertisement masks to prevent hardware deadlocks

    SPEED="$1"

    if [ "$SPEED" = "10" ]; then
        echo "Scheduling 10Mbps clamp (Super Purist)..."
        /usr/bin/sh -c "sleep 1 && sudo /usr/bin/ethtool -s end0 advertise 0x002" >/dev/null 2>&1 < /dev/null &
    elif [ "$SPEED" = "100" ]; then
        echo "Scheduling 100Mbps clamp (Purist)..."
        /usr/bin/sh -c "sleep 1 && sudo /usr/bin/ethtool -s end0 advertise 0x008" >/dev/null 2>&1 < /dev/null &
    elif [ "$SPEED" = "1000" ]; then
        echo "Releasing clamps. Restoring full 10/100/1000 portfolio (Standard)..."
        /usr/bin/sh -c "sleep 1 && sudo /usr/bin/ethtool -s end0 advertise 0x03f" >/dev/null 2>&1 < /dev/null &
    else
        echo "Usage: $0 [10|100|1000]"
        exit 1
    fi
    EOT

    # Create script to reboot or power off this machine
    cat <<'EOT' | sudo tee /usr/local/bin/pm-power
    #!/bin/bash
    # Reboots or powers off this machine on behalf of the web UI.
    # The command is detached so the caller returns immediately: on the Target
    # the SSH session closes cleanly, and on the Host the browser receives its
    # confirmation before the machine goes down.

    case "$1" in
        reboot)   ACTION="reboot" ;;
        poweroff) ACTION="poweroff" ;;
        *) echo "Usage: $0 [reboot|poweroff]" >&2; exit 1 ;;
    esac

    echo "Scheduling ${ACTION}..."
    /usr/bin/sh -c "sleep 2 && /usr/bin/systemctl ${ACTION}" >/dev/null 2>&1 < /dev/null &
    EOT

    # Make the new scripts executable
    sudo chmod -v +x /usr/local/bin/pm-*
    ```

4.  **Grant Sudo Permissions:**
    This step allows the `purist-app` user to run those scripts with root privileges and without needing an interactive terminal.
    ```bash
    cat <<'EOT' | sudo tee /etc/sudoers.d/purist-app
    # Tell sudo not to require a TTY for the purist-app user
    Defaults:purist-app !requiretty

    # Allow the purist-app user to run the specific control scripts without a password
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-get-status
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-toggle-mode
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-toggle-auto
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-restart-target
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-get-license-url
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-set-link
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-power
    EOT
    ```

5.  **Populate the Diretta License Cache File at Boot Time**
    Fetching the Diretta License URL requires an Internet connection. If we have Purist Mode enabled by default, the Target will never be able to fetch the URL. However, at boot time, we have Purist Mode disabled for up to 60 seconds in order to set the clock and check for a Diretta License activation. We can use that time window to fetch the URL also.
    ```bash
    # Download the script, set correct permissions, and place it in the system path
    curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/create-diretta-cache.sh
    sudo install -m 0755 create-diretta-cache.sh /usr/local/bin/
    rm create-diretta-cache.sh

    # Create a service for populating the license status cache
    cat <<'EOT' | sudo tee /etc/systemd/system/diretta-cache.service
    [Unit]
    Description=Asynchronous Diretta License Cache Collector
    After=network.target purist-mode-revert-on-boot.service
    Before=purist-mode-auto.service

    [Service]
    Type=oneshot
    RemainAfterExit=yes
    # systemd creates /run/diretta and keeps it across unit restarts
    RuntimeDirectory=diretta
    RuntimeDirectoryMode=0755
    RuntimeDirectoryPreserve=yes
    # Block execution cleanly here until the Host replies to a ping
    TimeoutStartSec=infinity
    ExecStartPre=/bin/bash -c "until ping -c 1 -q 172.20.0.1 &>/dev/null; do sleep 2; done"
    ExecStart=/usr/local/bin/create-diretta-cache.sh
    Restart=no

    [Install]
    WantedBy=multi-user.target
    EOT

    # Reload systemd to pick up the updated drop-in configuration
    sudo rm -rf /etc/systemd/system/purist-mode-revert-on-boot.service.d
    sudo systemctl daemon-reload
    sudo systemctl enable diretta-cache.service

    # Go ahead and run the script manually once
    sudo /usr/local/bin/create-diretta-cache.sh
    ls -l /run/diretta/license.cache
    ```

---

### **Part 2: Diretta Host Configuration**

Now, on the **Diretta Host**, we will perform all the steps to install and configure the web application. You should be logged in as the `audiolinux` user for this entire section.

1.  **SSH to the Diretta Host:**
    ```bash
    ssh diretta-host
    ```

2.  **Generate a Dedicated SSH Key:**
    This creates a new SSH key pair specifically for the web app. It will have no passphrase.
    ```bash
    [ -f ~/.ssh/purist_app_key ] || ssh-keygen -t ed25519 -f ~/.ssh/purist_app_key -N "" -C "purist-app-key"
    ```

3.  **Confirure SSH and Copy the Key to the Target:**
    This step will create an SSH config and securely copy the public key to the Target.
    ```bash
    mkdir -p ~/.ssh
    chmod go-rwx ~/.ssh
    cat <<'EOT' > ~/.ssh/config
    Host diretta-target target
        StrictHostKeyChecking no
        UserKnownHostsFile /dev/null
        GlobalKnownHostsFile /dev/null
        LogLevel ERROR
        ConnectTimeout 5
    EOT

    # Copy the public key to the Target's home directory
    echo "--> Copying public key to the Target..."
    scp -o StrictHostKeyChecking=accept-new ~/.ssh/purist_app_key.pub diretta-target:
    ```

4.  **Authorize the Key on the Target:**
    ```bash
    ssh diretta-target

    ```

    Once you are logged in to the Target, run this script to set up the key for the 'purist-app' user
    ```bash
    echo "--> Running setup script on the Target..."
    if [ -s purist_app_key.pub ]; then
    # Read the public key from the file we just copied
    PUB_KEY=$(cat purist_app_key.pub)

    # Ensure the .ssh directory exists and has correct permissions
    sudo mkdir -p /home/purist-app/.ssh
    sudo chmod 0700 /home/purist-app/.ssh

    # Create the authorized_keys file with the required security restrictions
    echo "command=\"sudo \$SSH_ORIGINAL_COMMAND\",from=\"172.20.0.1\",no-port-forwarding,no-x11-forwarding,no-agent-forwarding,no-pty ${PUB_KEY}" | sudo tee /home/purist-app/.ssh/authorized_keys > /dev/null

    # Set final ownership and permissions
    sudo chown -R purist-app:purist-app /home/purist-app/.ssh
    sudo chmod 0600 /home/purist-app/.ssh/authorized_keys

    # Clean up the copied public key file
    rm purist_app_key.pub

    echo "✅ SSH key has been successfully authorized on the Target."
    else
      echo "purist_app_key.pub not found. Repeat the previous step on the Host first."
    fi
    ```

5.  **Manually Test the Remote Commands (Recommended):**
    Before starting the web app, test the read-only remote commands from the **Diretta Host's** terminal to confirm the backend is working.
    ```bash
    # Test the Status Command (should return a JSON string)
    ssh -i ~/.ssh/purist_app_key purist-app@diretta-target '/usr/local/bin/pm-get-status'

    # Test the command for fetching license status.
    ssh -i ~/.ssh/purist_app_key purist-app@diretta-target '/usr/local/bin/pm-get-license-url'
    ```

6.  **Install Python via pyenv** on the **Diretta Host** (feel free to skip this step if you did this already to get the IR Remote working)
    Install `pyenv` and the latest stable version of Python.
    ```bash
    # Install build dependencies
    sudo pacman -Syu --noconfirm
    sudo pacman -S --noconfirm --needed base-devel git zlib bzip2 xz expat libffi openssl ncurses readline util-linux db gdbm sqlite vim jq

    # Install pyenv only if it's not already installed
    if [ ! -d "$HOME/.pyenv" ]; then
      echo "--- Installing pyenv ---"
      curl -fsSL https://pyenv.run | bash
    else
      echo "--- pyenv is already installed. Skipping installation. ---"
    fi

    # Configure shell for pyenv
    if grep -q 'pyenv init' ~/.bashrc; then
      :
    else
      cat <<'EOT'>> ~/.bashrc

    export PYENV_ROOT="$HOME/.pyenv"
    [[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"
    eval "$(pyenv init - bash)"
    eval "$(pyenv virtualenv-init -)"
    EOT
    fi

    # Source the file to make pyenv available in the current shell
    . ~/.bashrc

    # Install and set the latest Python version only if it's not already installed
    PYVER=$(pyenv install --list | grep -E '^\s{2}3\.[0-9]+\.[0-9]+$' | tail -n 1 | tr -d ' ')
    if ! pyenv versions --bare | grep -q "^${PYVER}$"; then
      # Get total memory in MB
      TOTAL_MEM=$(awk '/^MemTotal:/ {print int($2/1024)}' /proc/meminfo)

      if [ "$TOTAL_MEM" -lt 1900 ]; then
        echo "--- Physical RAM is ${TOTAL_MEM}MB. Limiting to 1 core to prevent lockup. ---"
        export MAKE_OPTS="-j1"
        export MAKEFLAGS="-j1"
        mkdir -p "$HOME/pyenv_build_scratch"
        export TMPDIR="$HOME/pyenv_build_scratch"
      else
        echo "--- Physical RAM is ${TOTAL_MEM}MB. Proceeding with parallel build. ---"
      fi

      echo "--- Installing Python ${PYVER}. This will take several minutes... ---"
      pyenv install $PYVER
      [ -n "$TMPDIR" ] && [ -d "$TMPDIR" ] && rm -rf "$TMPDIR"
    else
      echo "--- Python ${PYVER} is already installed. ---"
    fi

    pyenv global $PYVER
    ```

    **Note:** It's normal for the `Installing Python-3.15.2...` part to take ~10 minutes as it compiles Python from source. Don't give up! Feel free to relax to some beautiful music using your new Diretta zone in Roon while you wait. It should be available while Python is installing on the Host.

7.  **Install Avahi and Python Dependencies on the Diretta Host:**

    **Note:** OPTIONAL - If you have more than one Diretta Host on your network, please make sure that they have unique names. You can use a command like the following to rename this one before proceeding:

    ```bash
    # Optionally rename the Diretta Host if this is your second build on the same network
    sudo hostnamectl set-hostname diretta-host2
    ```

    This step runs on the **Diretta Host**. It installs the Avahi daemon and uses a `requirements.txt` file to install Flask into a dedicated virtual environment.
    ```bash
    # Install Avahi for .local name resolution
    sudo pacman -Syu --noconfirm
    sudo pacman -S --noconfirm avahi

    # Dynamically find the USB Ethernet interface name (e.g., enp... or enu1...)
    USB_INTERFACE=$(ip -o link show | awk -F': ' '/en[pu]/{print $2}')

    # Create a configuration override for Avahi to isolate it to the USB interface
    echo "--- Configuring Avahi to use interface: $USB_INTERFACE ---"
    sudo mkdir -p /etc/avahi/avahi-daemon.conf.d
    cat <<EOT | sudo tee /etc/avahi/avahi-daemon.conf.d/interface-scoping.conf
    [server]
    allow-interfaces=$USB_INTERFACE
    deny-interfaces=end0
    EOT

    # Avahi publishes the only name the Web UI answers to, so restart it if it dies
    sudo mkdir -p /etc/systemd/system/avahi-daemon.service.d
    cat <<EOT | sudo tee /etc/systemd/system/avahi-daemon.service.d/restart.conf
    [Unit]
    StartLimitIntervalSec=0

    [Service]
    Restart=always
    RestartSec=2
    EOT
    sudo systemctl daemon-reload

    # Enable and start the Avahi daemon
    sudo systemctl enable --now avahi-daemon.service

    # Create the application directory and the requirements file
    mkdir -p ~/purist-mode-webui
    echo "Flask" > ~/purist-mode-webui/requirements.txt

    # Create a virtual environment and install dependencies
    echo "--- Setting up Python environment for the Web UI ---"
    # Create the virtual environment only if it doesn't already exist
    if ! pyenv versions --bare | grep -q "^purist-webui$"; then
      echo "--- Creating 'purist-webui' virtual environment ---"
      pyenv virtualenv purist-webui
    else
      echo "--- 'purist-webui' virtual environment already exists ---"
    fi
    pyenv activate purist-webui
    pip install -r ~/purist-mode-webui/requirements.txt
    pyenv deactivate
    ```

8.  **Install the Flask App:**
    Download the Python script directly from GitHub into the application directory on the **Diretta Host**.
    ```bash
    curl -L https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/purist-mode-webui.py -o ~/purist-mode-webui/app.py
    ```

9. **Grant Port-Binding Capability**
    We need to give the Python exutable permission to bind to port 80 on the Diretta Host for our web app to start.
    ```bash
    # Install the package that provides the 'setcap' command
    sudo pacman -S --noconfirm --needed libcap

    # Find the real path to the Python executable, resolving all symbolic links
    PYTHON_EXEC=$(readlink -f /home/audiolinux/.pyenv/versions/purist-webui/bin/python)

    # Grant the port-binding capability directly to the final Python executable
    echo "Applying capability to the real file: ${PYTHON_EXEC}"
    sudo setcap 'cap_net_bind_service=+ep' "$PYTHON_EXEC"
    ```

10. **Install the Power Script and Grant Sudo Permissions on the Host:**
    The Host needs the same `pm-power` script as the Target, so the web UI can shut down both halves of the pair. Create it here as well:
    ```bash
    cat <<'EOT' | sudo tee /usr/local/bin/pm-power
    #!/bin/bash
    # Reboots or powers off this machine on behalf of the web UI.
    # The command is detached so the caller returns immediately: on the Target
    # the SSH session closes cleanly, and on the Host the browser receives its
    # confirmation before the machine goes down.

    case "$1" in
        reboot)   ACTION="reboot" ;;
        poweroff) ACTION="poweroff" ;;
        *) echo "Usage: $0 [reboot|poweroff]" >&2; exit 1 ;;
    esac

    echo "Scheduling ${ACTION}..."
    /usr/bin/sh -c "sleep 2 && /usr/bin/systemctl ${ACTION}" >/dev/null 2>&1 < /dev/null &
    EOT

    sudo chmod -v +x /usr/local/bin/pm-power
    ```

    Then grant the sudo permissions. This step is critical for allowing the web application to restart the necessary Roon-related services, and to reboot or power off the Host, without a password.
    ```bash
    cat <<'EOT' | sudo tee /etc/sudoers.d/webui-restarts
    # Allow the webui (running as audiolinux) to enforce host profiles and restart services
    audiolinux ALL=(ALL) NOPASSWD: /usr/bin/systemctl daemon-reload
    audiolinux ALL=(ALL) NOPASSWD: /usr/bin/systemctl restart roon-ir-remote.service
    audiolinux ALL=(ALL) NOPASSWD: /usr/bin/systemctl restart roonbridge.service
    audiolinux ALL=(ALL) NOPASSWD: /usr/bin/systemctl restart diretta_alsa.service
    audiolinux ALL=(ALL) NOPASSWD: /usr/bin/ethtool -s end0 *
    audiolinux ALL=(ALL) NOPASSWD: /usr/bin/mv /tmp/setting.inf.tmp /opt/diretta-alsa/setting.inf
    audiolinux ALL=(ALL) NOPASSWD: /usr/local/bin/pm-power
    EOT
    sudo chmod 0440 /etc/sudoers.d/webui-restarts
    ```

11. **Test the Flask App Interactively:**
    Now, run the app from the command line on the **Diretta Host** to ensure it starts correctly.
    ```bash
    cd ~/purist-mode-webui
    pyenv activate purist-webui
    python app.py
    ```
    You should see output indicating the Flask server has started on port **8080**. From another device, access [http://diretta-host.local:8080](http://diretta-host.local:8080). If it works, return to the SSH terminal and press `Ctrl+C` to stop the server.

12. **Create the `systemd` Service:**
    This service will run the web app automatically the **Diretta Host**, using the correct Python executable from our `pyenv` virtual environment.
    ```bash
    cat <<EOT | sudo tee /etc/systemd/system/purist-webui.service
    [Unit]
    Description=Purist Mode Web UI
    After=network-online.target
    Wants=network-online.target

    [Service]
    Type=simple
    User=${LOGNAME}
    Group=${LOGNAME}
    WorkingDirectory=/home/${LOGNAME}/purist-mode-webui
    ExecStart=/home/${LOGNAME}/.pyenv/versions/purist-webui/bin/python app.py
    Restart=on-failure
    RestartSec=5

    [Install]
    WantedBy=multi-user.target
    EOT
    ```

13. **Enable and Start the Web App:**
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl stop purist-webui.service
    sudo systemctl enable --now purist-webui.service
    ```

14. **Watch the logs for a bit:**
    ```bash
    journalctl -b -u purist-webui.service -f
    ```

15. **Test the web UI with the final URL:**
    Open a browser to [http://diretta-host.local](http://diretta-host.local) and watch the logs for any errors.

Type `CTRL-C` once you're satisfied that things are working as expected.

---

### **Access the Web UI**

You're all set! Open a web browser on your phone, tablet, or computer connected to the same network as the Diretta Host. Navigate to the main landing page:

[http://diretta-host.local](http://diretta-host.local)

---
> **A Note on Browser Security Warnings**
> When you first visit http://diretta-host.local, your browser will likely display a security warning stating that the connection is not secure. This is expected and safe to bypass. The warning appears because the connection uses standard `HTTP` instead of encrypted `HTTPS`, an intentional choice to minimize processing overhead on the audio device. Because the app runs only on your private home network and handles no sensitive data, you can confidently click "Continue to site."
---

From the landing page, a navigation bar at the top will guide you to the different control panels:

* **Home:** The main landing page with links to the different applications. It also carries the **Point-to-Point Link** panel, which reports the negotiated link speed and MTU, the `CycleTime` and `InfoCycle` periods currently set in `setting.inf`, and the highest DSD and PCM formats those values support. While music plays it also measures the link itself and shows what it finds beneath each configured figure: the cycle the Host is actually transmitting on, the interval the Target is actually reporting at, the mean frame size, and the share of the wire in use. A measured figure carries a `~` for its first few seconds, while it is still an approximation rather than a finding. Hovering over any cell in a desktop browser explains what that value means. The format figures are derived from the one-transmission-per-cycle rule described in [**Appendix 9**](#22-appendix-9-optional-jumbo-frames-optimization), so they move as you work through the jumbo frame tiers, and the two cycle periods change again between Purist and Super Purist modes. Two MTU faults are called out in red when the panel has the evidence for them: the Host and Target disagreeing about the interface MTU — the silent failure where the link comes up but every full-size frame is discarded — and the Target's own `EtherMTU` differing from its own interface, which leaves Diretta framing smaller than every figure above assumes. Both need a visit to the **Purist Mode** tab to be checked, because no other page asks the Target anything; until then the panel takes the two ends to agree, which they will unless you have changed one of them on its own. Until the Diretta Target is licensed, the page also carries a **License Activation Required** card holding that Target's own purchase link and a **Restart Services** button to press once the purchase has gone through; the card disappears as soon as the Target reports itself licensed. While it is there, anything playing above the trial's 48 kHz ceiling — which is every native DSD rate — is shown in yellow beneath the format figures, because the Target will stop it after six minutes.

* **Power Button:** The red power button in the top right corner of every page offers **Reboot System** and **Power Off System**. Both act on the pair, shutting the Target down first and the Host a few seconds later, because the Target is only reachable through the Host. Each choice asks for confirmation before anything happens. After a power off, both machines must be switched back on by hand.

* **Purist Mode App:** This page contains the controls for toggling Purist Mode and its auto-start behavior on the Diretta Target. It automatically refreshes every 30 seconds to show the current status.

* **IR Remote App:** This link appears only when you have completed the IR remote setup (Appendix 2) *and* Roon Bridge is installed on the Host, since the remote drives a Roon zone. If you add Roon Bridge later, the tab shows up on its own. This page provides a simple form to view and update the Roon Zone name your remote will control. This page does not auto-refresh, so you can take as long as you need to make your edits.

### 🔗 Note on Full Web UI Functionality

The **Super Purist** tier does not appear in the web UI until you complete the hardware and service configurations in [**Appendix 8: Optional Purist Network Speeds**](#21-appendix-8-optional-purist-network-speeds). The interface relies on the scripts, flags, and `limit-speed-100m.service` established there to move and hold the physical link speed, so until they exist the Purist Mode page offers only Standard and Purist.

> ---
> ### ✅ Checkpoint: Verify Your Web UI Setup
>
> The Purist Mode Web UI should now be operational. To verify all components of this complex feature, proceed to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on both the Host and the Target.
>
> ---

## 18. Appendix 5: System Health Checks

After completing major sections of this guide, it's a good idea to run a quick quality assurance (QA) check to verify that everything is configured correctly.

We've created a smart script that automatically detects whether you are running it on the **Diretta Host** or the **Diretta Target** and performs the appropriate set of checks.

### **How to Run the Check**

On either the Host or the Target, run the following single command. It will download and execute the QA script, providing a detailed report of your system's status. If you have just rebooted, wait about a minute first, because some services start late.

```bash
curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/main/scripts/qa.sh | sudo bash
```

---

## 19. Appendix 6: Optional Realtime Performance Tuning

The following steps are optional but recommended for users seeking to extract the absolute maximum performance from their Diretta setup. The strategy, based on advice from AudioLinux author Piero, is to create the most stable and electrically quiet environment possible on both the Host and Target devices.

This is achieved by using **CPU isolation** to dedicate specific processor cores to audio tasks, shielding them from the operating system, and carefully tuning **realtime priorities** to ensure the audio data path is never interrupted.

> **Note:** This is an advanced tuning process. Please ensure your core Diretta system is fully functional by completing sections 1-9 of the main guide before proceeding. Proper cooling for both Raspberry Pi devices is essential.

---

### **Part 1: Optimizing the Diretta Target**

The goal for the Target is to make it a pure, low-latency audio endpoint. We will isolate the Diretta application on a single, dedicated CPU core and give it a high, but not excessive, realtime priority.

#### **Step 6.1: Isolate a CPU Core for the Audio Application**

This step dedicates one CPU core exclusively to the Diretta Target application.

1.  SSH to the Diretta Target:
    ```bash
    ssh diretta-target
    ```
2.  Enter the AudioLinux menu system:
    ```bash
    menu
    ```
3.  Navigate to the **ISOLATED CPU CORES configuration** menu (under **SYSTEM menu**).

4.  Confirm that isolated cores is disabled. If not, use option 3 to disable it:
    ```text
    ISOLATED CORES CONFIGURATION
    This option will divide CPU cores in 2 or more sets: one for audio services, one for system processes
    After you can specify the CPU core set used by each audio service
    You can also assign Audio or Network IRQ to specific cores

    Isolated cores is disabled

    Please chose your option:
    1) Configure and enable
    2) Edit configuration (for experts)
    3) Enable/disable (keep configuration)
    4) Exit
    ?
    ```

5.  Navigate back to the **ISOLATED CPU CORES configuration** menu (under **SYSTEM menu**). Follow the prompts exactly as shown below to isolate **cores 2 and 3** and assign the Diretta application to it.
    ```text
    Please chose your option:
    1) Configure and enable
    2) Edit configuration (for experts)
    3) Enable/disable (keep configuration)
    4) Exit
    ?
    1

    How many groups do you want to create? (1 or more)
    ?1
    Please type the cores of the group 1:
    ?2,3

    Type the service that should be confined to group 1...
    ?diretta_alsa_target

    Please type the Address (iSerial) number of your card(s)...
    ?end0
    ```

6.  After the process completes, exit back to the terminal.

> **A Note on Automatic IRQ Affinity:** You may notice the script reports that it has also isolated the `end0` network IRQs to the same core. This is not a bug, but an intelligent optimization. The script automatically pins the network interrupts to the same core as the application using the network, creating the most efficient data path possible.

#### **Step 6.2: Disable the legacy `rtapp` timer**
```bash
sudo systemctl stop rtapp.timer
sudo systemctl disable rtapp.timer
```

#### **Step 6.3: Reboot to pick up the changes.**
```bash
sudo sync && sudo reboot
```

---

### **Part 2: Optimizing the Diretta Host**

The goal for the Host is to give the Diretta service threads dedicated processing resources, but without using high realtime priorities. CPU isolation is a more powerful tool here, as it prevents the processes from being interrupted in the first place.

#### **Step 6.4: Isolate CPU Cores for Audio Applications**

This step dedicates two CPU cores to handle the Diretta Host service threads.

1.  SSH to the Diretta Host:
    ```bash
    ssh diretta-host
    ```
2.  Enter the AudioLinux menu system:
    ```bash
    menu
    ```
3.  Navigate to the **ISOLATED CPU CORES configuration** menu (under **SYSTEM menu**).

4.  Confirm that isolated cores is disabled. If not, use option 3 to disable it:
    ```text
    ISOLATED CORES CONFIGURATION
    This option will divide CPU cores in 2 or more sets: one for audio services, one for system processes
    After you can specify the CPU core set used by each audio service
    You can also assign Audio or Network IRQ to specific cores

    Isolated cores is disabled

    Please chose your option:
    1) Configure and enable
    2) Edit configuration (for experts)
    3) Enable/disable (keep configuration)
    4) Exit
    ?
    ```

5.  Navigate back to the **ISOLATED CPU CORES configuration** menu (under **SYSTEM menu**). Follow the prompts to isolate **cores 2 and 3** and allocate them to Diretta ALSA.
    ```text
    Please chose your option:
    1) Configure and enable
    2) Edit configuration (for experts)
    3) Enable/disable (keep configuration)
    4) Exit
    ?
    1

    How many groups do you want to create? (1 or more)
    ?1
    Please type the cores of the group 1:
    ?2,3

    Type the service that should be confined to group 1...
    ?diretta_alsa

    Please type the Address (iSerial) number of your card(s)...
    ?end0
    ```

6.  After the process completes, exit back to the terminal.

---

#### **Step 6.5: Disable the legacy `rtapp` timer**
```bash
sudo systemctl stop rtapp.timer
sudo systemctl disable rtapp.timer
```

> **Warning:** Check this again whenever you enable an audio service. Enabling any service from the AudioLinux menu, such as Roon Bridge, MPD, UPMPDCLI or Squeezelite, can turn this timer back on. The timer can raise Diretta's audio threads above the network port's priority, and we suspect this can freeze the Host during playback: the music stops and new SSH logins hang. To check, run `systemctl is-enabled rtapp.timer`. If the answer isn't `disabled`, repeat the two commands above, then reboot the Host. Turning the timer off doesn't undo the priorities it has already changed.

#### **Step 6.6: Reboot to pick up the changes.**
```bash
sudo sync && sudo reboot
```

## 20. Appendix 7: Optional IRQ and Thread Optimizations

### Part 1: Diretta Target USB Path Isolation
By default, even when CPU cores are isolated, USB interrupts may still compete for resources on the "noisy" system cores (0 and 1). This script dynamically identifies the specific USB controller your DAC is connected to and pins its hardware interrupts to your isolated audio cores (2 and 3).  On the Raspberry Pi 5, the USB controllers are managed by the RP1 chip, allowing us to steer hardware interrupts to specific cores.

**Note:** On the Raspberry Pi 4, every USB port sits behind a single controller whose interrupt cannot be moved off core 0. The script detects this and instead pins the kernel thread that does the actual USB work to cores 2 and 3, then installs a small service that repeats this at every boot. Only a brief wake-up signal remains on core 0. The script leaves the settings for both boards in place whichever one you run it on, so a card or image prepared on one also works in the other; the settings for the absent board do nothing.

1.  Ensure your DAC is powered on and connected to the Target.
2.  Start music playback to the Diretta Target. This ensures the script can detect active interrupt traffic; a Raspberry Pi 4 does not need it. If you don't have anything handy, you can run this command on the Host:
    ```bash
    aplay /usr/share/sounds/alsa/Noise.wav
    ```
3.  Run the following command on the Diretta Target:
    ```bash
    curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/usb-isolation.sh | sudo bash
    ```
4.  Reboot to pick up the changes:
    ```bash
    sudo sync && sudo reboot
    ```

**What this does:** The script locates the active DAC path (e.g., xhci-hcd:usb1 or xhci-hcd:usb3). It pins that path right away, then adds both USB 2.0 ports to your AudioLinux isolation group to create a 100% isolated data path from network-in to USB-out. You can move the DAC to the other USB 2.0 port later without running the script again. On a Raspberry Pi 4, it instead pins the xHCI IRQ thread (`irq/<n>-xhci_hcd`) to cores 2 and 3 and enables `usb-irq-thread-isolation.service` to repeat this at boot.

---

### Part 2: Diretta Host Thread Optimization

With the real-time kernel optimizations in place, the Diretta Host can now handle a more aggressive packet interval, which can lead to improved sound quality. This final step reduces the `CycleTime` parameter from 800 to 514 microseconds. This smaller timing gap between packets ensures that all content up to DSD256 and DXD (32-bit, 352.8 kHz) will require only one packet per cycle. We can also schedule Diretta threads to specific cores.

1.  SSH to the **Diretta Host** if you are not still logged in.
2.  Run the following command to apply the optimized setting:
    ```bash
    cat <<'EOT' | sudo tee /opt/diretta-alsa/setting.inf
    [global]
    Interface=end0
    Broadcast=disable
    ScanOnlineStop=enable
    ScanInterval=
    TargetProfileLimitTime=0
    ThredMode=16
    InfoCycle=51400
    FlexCycle=disable
    CycleTime=514
    CyclePrio=0
    CycleMinTime=
    Debug=nolog
    DebugTarget=disable
    periodMax=64
    periodMin=16
    periodSizeMax=38400
    periodSizeMin=2048
    syncBufferCount=8
    alsaUnderrun=enable
    alsaUnderrunSleep=0
    alsaUnderrunClear=disable
    unInitMemDet=disable
    CpuSend=2
    CpuOther=3
    CPUFLOW=3
    LatencyBuffer=0
    disConnectDelay=enable
    disConnectWorkaround=disable
    singleMode=
    EOT
    ```
3.  Restart the Diretta service for the change to take effect:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl restart diretta_alsa.service
    ```

> ---
> ### ✅ Checkpoint: Verify Your Realtime Tuning
>
> Your advanced realtime tuning should now be complete. To verify all components of this new configuration, please return to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on both the Host and the Target.
>
> ---

## 21. Appendix 8: Optional Purist Network Speeds

**Objective:** Reduce electrical noise and improve OS scheduler precision by limiting the dedicated network link speed and explicitly disabling Energy Efficient Ethernet (EEE).

While counter-intuitive, reducing the link speed from 1 Gbps to 100 Mbps (or even 10 Mbps) on the dedicated link (`end0`) can improve sound quality. The lower operating frequency of 100BASE-TX (31.25 MHz vs 62.5 MHz) generates less RFI. In the extreme, lowering the frequency to 10 Mbps reduces the frequency to 10 Mhz). Furthermore, ensuring EEE is disabled prevents the link from entering sleep states, eliminating potential latency spikes (flapping) and ensuring rock-solid stability on Raspberry Pi 5 hardware.

> ---
> ### 🎧 Deep Dive: Why a 10 Mbps Limit Restores Sonic "Calm"
>
> Restricting your dedicated audio link to 10 Mbps introduces strict format limitations—capping your playback at **Native DSD64** and **32-bit/96 kHz PCM**. However, for audiophiles who prioritize redbook CD quality or standard high-res files, the trade-off yields profound sonic benefits by addressing the root causes of digital glare.
>
> * **Drastically Lower Carrier Frequencies:** Standard Gigabit Ethernet operates at a high-frequency carrier signal of 62.5 MHz (using complex multi-level encoding). Dropping down to 100 Mbps lowers this to 31.25 MHz. Stepping all the way down to a 10 Mbps link (10BASE-T) utilizes a beautifully simple Manchester encoding scheme running at a native carrier frequency of just **10 MHz**. This massive reduction in operating frequency significantly lowers the radio frequency (RFI) emissions generated inside the chassis and along the cable.
> * **Reduced Processing Overhead on the Target:** High-bandwidth networks force the network interface card (NIC) and CPU to handle data packets at a rapid, aggressive cadence. By capping the link speed to match the actual demands of standard audio data, you drastically reduce the sheer volume of network interrupts the Target's operating system must process.
> * **Synergy with Diretta's Core Philosophy:** The entire goal of the Diretta protocol is to eliminate bursty processing and stabilize current draw. A 10 Mbps pipe acts as a physical equalizer for the data flow, preventing the high-speed data spikes that cause power supply fluctuations.
>
> The result of this "Super Purist" constriction is an instantly recognizable drop in the digital noise floor. Listeners frequently report a wider, more relaxed soundstage, cleaner high-frequency transient tracking, and an overall sense of analog ease and calm that perfectly complements what AudioLinux and Diretta are trying to achieve.
> ***

> **Note:** You may see "buffer low" warnings in the Target logs (`LatencyBuffer` dropping to 1). This is normal behavior due to the increased serialization latency of the slower link and does not cause audible dropouts.

### Step 1: Configure Host and Target (Disable EEE)

Energy Efficient Ethernet (EEE) can cause link instability on some hardware combinations. We will create a service to explicitly disable it on **both** the Host and the Target to ensure consistent behavior.

**Create the disable service:** *(Perform on BOTH Host and Target)*

```bash
cat <<'EOT' | sudo tee /etc/systemd/system/disable-eee.service
[Unit]
Description=Disable EEE on end0 for Link Stability
After=network.target
BindsTo=sys-subsystem-net-devices-end0.device
After=sys-subsystem-net-devices-end0.device

[Service]
Type=oneshot
# Wait up to 5 seconds for the interface to actually show as UP
ExecStartPre=/usr/bin/bash -c 'for i in {1..5}; do if ip link show end0 | grep -q "UP"; then exit 0; fi; sleep 1; done; exit 1'
# Now set the hardware optimization
ExecStart=-/usr/bin/ethtool -s end0 advertise 0x03f
ExecStart=-/usr/bin/ethtool --set-eee end0 eee off
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOT

sudo systemctl daemon-reload
sudo systemctl enable --now disable-eee.service
```

### Step 2: Flag the Target (For QA)

To ensure the **Target QA Script** knows to validate this specific configuration, create a marker file on the Target:

```bash
sudo touch /etc/diretta-100m
```

### Step 3: Configure the Host (Speed Limit)
We will create a service on the **Host** that forces it to advertise *either* 10 Mbps or 100 Mbps Full Duplex, depending on if "Super Purist" mode is enabled. The Target will automatically detect the speed change and match it.

**Create the restriction script and service:** *(Perform on Host Only)*
```bash
cat <<'EOT' | sudo tee /usr/local/bin/set-link-speed.sh
#!/bin/bash
# Set link speed based on the Super Purist web UI flag using safe advertisement masks
FLAG_FILE="/home/audiolinux/purist-mode-webui/super_purist.flag"
INTERFACE="end0"

# CRITICAL: Wait up to 60 seconds for the physical interface to initialize carrier link layer
echo "Synchronizing with physical link layer..."
for i in {1..60}; do
    if [ -f /sys/class/net/$INTERFACE/carrier ] && [ "$(cat /sys/class/net/$INTERFACE/carrier 2>/dev/null)" "==" "1" ]; then
        echo "Physical link layer detected after $i seconds."
        break
    fi
    sleep 1
done

# Apply the advertisement mask based on flag state
if [ -f "$FLAG_FILE" ]; then
    echo "Super Purist flag detected. Advertising 10 Mbps Full Duplex..."
    /usr/bin/ethtool -s $INTERFACE advertise 0x002
else
    echo "Standard/Purist mode. Advertising up to 100 Mbps Full Duplex..."
    /usr/bin/ethtool -s $INTERFACE advertise 0x00a
fi

# Platform-specific negotiation handling
if grep -q "Raspberry Pi 4" /proc/device-tree/model 2>/dev/null; then
    echo "Raspberry Pi 4 detected. Triggering mandatory hardware renegotiation pulse..."
    /usr/bin/ethtool -r $INTERFACE
elif grep -q "Raspberry Pi 5" /proc/device-tree/model 2>/dev/null; then
    echo "Raspberry Pi 5 detected. Internal phylib automatic pulse relied upon; skipping manual reset."
else
    /usr/bin/ethtool -r $INTERFACE || true
fi

echo "Link speed policy successfully finalized."
EOT
sudo chmod +x /usr/local/bin/set-link-speed.sh

cat <<'EOT' | sudo tee /etc/systemd/system/limit-speed-100m.service
[Unit]
Description=Set end0 link speed for Audio Purity
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecCondition=/usr/bin/ip link show end0
ExecStart=/usr/local/bin/set-link-speed.sh
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOT

echo "Enable and start the service:"
sudo systemctl daemon-reload
sudo systemctl enable --now limit-speed-100m.service
```

***
> **Note on Playback Latency:**
> You may notice a slight increase in the delay between pressing "Play" and hearing music (up to ~1 second). This is expected behavior. By restricting the link to 10 or 100 Mbps, we are intentionally throttling the initial data burst to ensure the connection operates at a lower, quieter frequency. The system is trading instantaneous start times for a steadier, lower-noise steady state during playback.
***

>
>
> ---
>
> ### ✅ Checkpoint: Verify Network Configuration
>
> Your dedicated network link is now configured for "Purist" 100Mbps operation. To verify that the Host service is active and the Target has correctly negotiated the speed (detected via the marker file), please return to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on both the Host and the Target.
>
> ---

## 22. Appendix 9: Optional Jumbo Frames Optimization
This section optimizes the transport for high-bandwidth efficiency.

#### **Step 1:** Prepare Interfaces

We must temporarily force the network interfaces to the largest jumbo MTU this kernel will accept, to verify kernel support and prepare for the link test. The block tries **10222** and falls back to **9000**; a driver refuses an MTU above its own ceiling outright, changing nothing, so trying the larger one first costs nothing.

**Run this on the Target first, then the Host:**

```bash
sudo sh -c 'ip link set end0 down; sleep 2; for m in 10222 9000; do ip link set end0 mtu $m 2>/dev/null && break; done; ip link set end0 up'
end0_mtu=$(ip link show dev end0 | awk '/mtu/ {print $5}')
case "$end0_mtu" in
  10222) echo "SUCCESS: This kernel accepts MTU 10222. Proceed to Step 2." ;;
  9000)  echo "SUCCESS: This kernel accepts MTU 9000. Proceed to Step 2." ;;
  *)     echo "STOP: This kernel does not appear to carry any jumbo MTU." ;;
esac
```

*If you see "STOP" on **either** Host or Target, do not proceed. Your kernel is missing the required patch.*

*The two machines need not agree here. This step reports what each **kernel** will accept: both boards accept 10222 on the current LTS kernel, while a Pi 4 on an older kernel stops at 9000 or lower. Accepting an MTU does not mean the link will carry it, so Steps 2 and 3 settle the pair on the largest tier that passes a test of the link itself. That result depends on link speed: run these steps with the link at the speed you listen at, which is 100 Mb/s if you completed [**Appendix 8**](#21-appendix-8-optional-purist-network-speeds), with Super Purist turned off. If you change that speed later, run this appendix again.*

---

#### **Step 2:** Automated Target Configuration

SSH into the Target (`diretta-target`) and paste the following block.

```bash
# 1. Wait for the link to settle after Step 1, then detect the largest MTU it carries
echo "Testing Link Capability..."
for _ in {1..10}; do
  ping -c 1 -w 1 host &>/dev/null && break
  sleep 1
done

if ping -c 1 -w 1 -M "do" -s 10194 host &>/dev/null; then
  NEW_MTU=10222
  echo "SUCCESS: MTU 10222 supported."
elif ping -c 1 -w 1 -M "do" -s 8972 host &>/dev/null; then
  NEW_MTU=9000
  echo "SUCCESS: MTU 9000 supported."
elif ping -c 1 -w 1 -M "do" -s 3796 host &>/dev/null; then
  NEW_MTU=3824
  echo "SUCCESS: MTU 3824 supported."
elif ping -c 1 -w 1 -M "do" -s 2004 host &>/dev/null; then
  NEW_MTU=2032
  echo "SUCCESS: MTU 2032 supported."
else
  echo "FAIL: Link cannot support Jumbo Frames. Reverting to safe defaults."
  sudo ip link set end0 mtu 1500
  false
fi && {
  # 2. Apply System Network Config
  echo "Configuring /etc/systemd/network/end0.network..."
  cat <<EOF | sudo tee /etc/systemd/network/end0.network
[Match]
Name=end0

[Link]
MTUBytes=$NEW_MTU

[Network]
Address=172.20.0.2/24
Gateway=172.20.0.1
DNS=1.1.1.1
EOF
  sudo systemctl daemon-reload
  sudo networkctl reload

  # 3. Apply Diretta Config
  echo "Configuring Diretta Target..."
  CONF="/opt/diretta-alsa-target/diretta_app_target_setting.inf"
  sudo sed -i '/^ExtEtherMTU=/d' $CONF
  sudo sed -i '/^EtherMTU=/d' $CONF

  echo "ExtEtherMTU=$((NEW_MTU + 14))" | sudo tee -a $CONF
  echo "EtherMTU=$NEW_MTU" | sudo tee -a $CONF
  sudo systemctl restart diretta_alsa_target
  echo "DONE: Target optimization complete."
}

```

---

#### **Step 3:** Automated Host Configuration

SSH into the Host (`diretta-host`) and paste the following block. It will probe the link, configure the permanent network settings, and update Diretta.

```bash
# 1. Wait for the link to settle, then detect the largest MTU it carries
echo "Testing Link Capability..."
for _ in {1..10}; do
  ping -c 1 -w 1 target &>/dev/null && break
  sleep 1
done

if ping -c 1 -w 1 -M "do" -s 10194 target &>/dev/null; then
  NEW_MTU=10222
  echo "SUCCESS: MTU 10222 supported."
elif ping -c 1 -w 1 -M "do" -s 8972 target &>/dev/null; then
  NEW_MTU=9000
  echo "SUCCESS: MTU 9000 supported."
elif ping -c 1 -w 1 -M "do" -s 3796 target &>/dev/null; then
  NEW_MTU=3824
  echo "SUCCESS: MTU 3824 supported."
elif ping -c 1 -w 1 -M "do" -s 2004 target &>/dev/null; then
  NEW_MTU=2032
  echo "SUCCESS: MTU 2032 supported."
else
  echo "FAIL: Link cannot support Jumbo Frames. Reverting to safe defaults."
  sudo ip link set end0 mtu 1500
  false
fi && {
  # 2. Apply System Network Config
  echo "Configuring /etc/systemd/network/end0.network..."
  cat <<EOF | sudo tee /etc/systemd/network/end0.network
[Match]
Name=end0

[Link]
MTUBytes=$NEW_MTU

[Network]
Address=172.20.0.1/24
EOF
  sudo systemctl daemon-reload
  sudo networkctl reload

  # 3. Apply Diretta Config
  echo "Configuring Diretta Host..."

  # CycleTime only reaches the wire when the Host uses its own profile. Leave
  # TargetProfileLimitTime non-zero and Diretta's automatic target profile
  # elects the cycle instead, silently ignoring every value set below.
  sudo sed -i 's/^TargetProfileLimitTime=.*/TargetProfileLimitTime=0/' /opt/diretta-alsa/setting.inf

  # Disable FlexCycle: a fixed send grid, with clock drift absorbed in the frame size
  sudo sed -i 's/^FlexCycle=.*/FlexCycle=disable/' /opt/diretta-alsa/setting.inf

  # Conditional CycleTime and InfoCycle Optimization
  if [ "$NEW_MTU" -eq 10222 ]; then
    echo "Optimization: MTU 10222. Holding CycleTime at 1500us."
    sudo sed -i 's/^CycleTime=.*/CycleTime=1500/' /opt/diretta-alsa/setting.inf
    sudo sed -i 's/^InfoCycle=.*/InfoCycle=150000/' /opt/diretta-alsa/setting.inf
  elif [ "$NEW_MTU" -eq 9000 ]; then
    echo "Optimization: MTU 9000. Relaxing CycleTime to 1500us."
    sudo sed -i 's/^CycleTime=.*/CycleTime=1500/' /opt/diretta-alsa/setting.inf
    sudo sed -i 's/^InfoCycle=.*/InfoCycle=150000/' /opt/diretta-alsa/setting.inf
  elif [ "$NEW_MTU" -eq 3824 ]; then
    echo "Optimization: MTU 3824. Relaxing CycleTime to 1300us."
    sudo sed -i 's/^CycleTime=.*/CycleTime=1300/' /opt/diretta-alsa/setting.inf
    sudo sed -i 's/^InfoCycle=.*/InfoCycle=130000/' /opt/diretta-alsa/setting.inf
  else
    echo "Optimization: MTU 2032. Setting CycleTime to 696us."
    sudo sed -i 's/^CycleTime=.*/CycleTime=696/' /opt/diretta-alsa/setting.inf
    sudo sed -i 's/^InfoCycle=.*/InfoCycle=69600/' /opt/diretta-alsa/setting.inf
  fi

  sudo systemctl restart diretta_alsa
  echo "DONE: Host optimization complete."
}
```

#### **Step 4:** Reboot to Pick up MTU Changes
Reboot **both** machines, the Target first, then the Host. Do not skip this: a Raspberry Pi 5 refuses to change the MTU while `end0` is up (`networkctl reload` logs `Device or resource busy`), so the new `MTUBytes` value only takes effect at the next boot:
```bash
sudo sync && sudo reboot
```

*That completes the setup. The boards take a minute or two to come back; what follows explains where these numbers come from, and asks nothing of you.*

***
> **Note on MTU Tiers and `CycleTime`:**
> `CycleTime` is derived, not chosen. Each value is the most relaxed setting at which the highest supported format still fits into a **single transmission per cycle**. The ceiling is `8 × floor((MTU - 2) / 8) / (2.8224 × 1.03)`, where 2 bytes is Diretta's own header — it runs raw L2 on ethertype `0xcb4b`, with no IP or UDP beneath it — and 2.8224 bytes/µs is the rate of DSD256 and DXD (32-bit, 352.8 kHz); the `floor` rounds the payload down to whole 8-byte stereo samples, and 1.03 is the 3% headroom Diretta reserves for clock drift when `FlexCycle` is disabled. That divisor is the binding format at every MTU up to 9000; at 10222 a faster one binds instead, for the reason set out below the table.
>
> All of this depends on **`TargetProfileLimitTime=0`**, which is why every configuration block above sets it. AudioLinux ships `200`, and at any non-zero value Diretta hands cycle selection to its automatic target profile: the Host then transmits on a cycle of the profile's choosing and `CycleTime` has no effect at all. Measured on an MTU 3824 link, `200` elects a flat 2000 µs whatever `CycleTime` says — enough that DXD needs two transmissions per cycle and 768 kHz needs four, the exact fragmentation these tiers exist to prevent. The trade is that `0` gives up the profile's automatic fallback to lighter processing under Host load. If you ever refresh these blocks against a stock install, keep the `0`.
>
> **Why `FlexCycle` is disabled.** Enabled, Diretta keeps every frame the same size and tracks the Target's clock by nudging the send timing, so consecutive cycles drift together by several microseconds. Disabled, the Host sends on a fixed grid and absorbs the clock difference by adding or dropping a sample now and then. Measured on a Pi 5 Host and Pi 4 Target at every tier in the table below, at MTU 1500 with both of its cycles, and in Super Purist, the fixed grid was never worse, and at the longer cycles it cut packet jitter by between 1.5 and 10 times — an interquartile range of 4.0 µs became 0.4 µs at 1800 µs — with no underruns or errors in any ten-minute run. Its one cost is the 3% headroom in the formula above, which is why the 2032 tier uses 696 µs rather than 700 µs.
>
> | Link MTU | `CycleTime` | Ceiling | Notes |
> | :--- | :--- | :--- | :--- |
> | 2032 | 696 µs | 696 µs | The ceiling itself; 700 µs fits the MTU but not the 3% headroom |
> | 3824 | 1300 µs | 1312 µs | Largest round value under the ceiling |
> | 9000 | 1500 µs | 3093 µs | Capped deliberately; past 2000 µs the returns diminish |
> | 10222 | 1500 µs | 3514 µs | Same cycle as 9000; the extra bytes buy a format, not a longer cycle |
>
> These four are not grades of a thing and have no names here. They are simply the sizes a Raspberry Pi's Ethernet driver has been patched to receive at one time or another, plus the one a Pi 5's receive buffer allows outright. Which of them your pair can reach follows from the kernel you are running and the boards you own; it is not something you select. Steps 2 and 3 take whichever size the link answers to and set `CycleTime` from it.
>
> A larger MTU buys a longer, quieter cycle. At 9000 the limit stops being arithmetic and becomes listening preference.
>
> **Why 10222 does not relax `CycleTime` any further.** Every tier up to 9000 spends its extra bytes on a longer, quieter cycle. This one spends them on payload instead, and holds the cycle at 1500 µs. What a cycle can carry is `(MTU - 2) / CycleTime` bytes per µs: **5.9987** at MTU 9000, **6.8133** at 10222. Stereo 32-bit 768 kHz needs **6.1440**, so it misses one transmission per cycle at 9000 by 218 bytes and is sent as two frames instead; at 10222 it fits with room to spare. Nothing else on this platform asks for more — DSD512 and 2xDXD both need 5.6448 and already fit at 9000 — so this tier exists for exactly one format, and only because splitting it across two frames is the fragmentation these tiers were built to avoid.
>
> **10222 is a hardware ceiling, not a round number.** The Raspberry Pi 5's `macb` driver has a 10240-byte receive buffer; subtract the 14-byte Ethernet header and the 4-byte FCS and 10222 is what remains. It is therefore the largest MTU a Pi 5 will accept at all, and so the highest value any pair containing one can agree on. A Pi 4 on a current kernel advertises a great deal more — 16347 — but this guide declines that headroom deliberately: it reaches into a band where oversized frames corrupt silently instead of being refused, and it buys no format this platform can play. 10222 is the ceiling this project supports until a kernel proves stable above it on **both** boards.
>
> The 10222 tier was measured on kernel `6.18.50-2`, with a Pi 5 Host and Pi 4 Target, at both of the speeds these modes use. At 100 Mb/s: 12,000 single frames at 10194 bytes with none lost, sustained bursts at line rate in both directions, and no error counter moving at either end. At 10 Mb/s in Super Purist: a further 2,000, a thousand in each direction, with none lost — round-tripping in 16.607 ms one way and 16.617 ms the other, against the 16.39 ms that 10222 bytes of pure serialization predicts, with standard deviations of six and seven microseconds. Nothing was ever retried or requeued, and the two directions agree to within 10 µs. This matters even though Super Purist cannot use the bandwidth, because the MTU persists across a mode change: the link stays at 10222 while running at 10 Mb/s, so the tier has to be safe there regardless. On that kernel it has not been soaked at 1 Gb/s, which is the Standard-mode speed on a system that has not applied [**Appendix 8**](#21-appendix-8-optional-purist-network-speeds).
>
> **Why 3824 and not 3840?** Both are the same driver buffer measured at two layers, and neither was ever a property of the silicon. On the kernels of the day the Raspberry Pi 4's `bcmgenet` driver set its RX ready threshold to `0xF0` in units of 16 bytes — a **3840-byte receive buffer**. Subtract the 2-byte alignment pad and the 14-byte Ethernet header and **3824** is the largest L3 MTU that fits; the 2032 tier is the same arithmetic on the stock 2048-byte buffer.
>
> These tiers exist because those were the largest MTUs the prevailing kernel would carry on a Pi 4 — not because the board could do no better. The AudioLinux LTS realtime kernel now carries a patch that takes the same hardware well past **3824**, with no bootloader or EEPROM change, but how far depends on the kernel and on the link speed. `6.18.50-2` and `6.18.53-1` carried **10222** at 100 Mb/s. `6.18.67-1`, the LTS kernel in AudioLinux `550`, still accepts 10222 in Step 1 on both boards, but at 100 Mb/s the largest frames arrive corrupted and are dropped, so the ladder in Steps 2 and 3 settles on **9000**. Measured on a pair of Pi 5s with 25 pings at each size: at 100 Mb/s all 25 arrived at MTU 9058, 8 at 9088, and none at 9128 or above, while at 10 Mb/s and 1 Gb/s all 25 arrived even at 10222. Settling on 9000 costs only 32-bit 768 kHz, which goes back to two frames per cycle; `CycleTime` stays at 1500 µs, and everything through DSD512 and 2xDXD still fits in one. Mind which kernel you install, though: the patch has landed unevenly. The newer `7.1.8-1` carries only the 2032 patch, so choosing *Audiolinux last RT LTO* in the kernel updater costs a Pi 4 two tiers and drops `CycleTime` from 1500 µs to 696 µs. That is why all four tiers stay documented: Steps 2 and 3 test the live link and take the largest tier your kernel and hardware actually carry.
>
> Whichever tier you land on, never set an MTU by hand. The driver accepts values it cannot actually receive, then silently discards every full-size frame, leaving a link that looks up but carries no music. Step 1 confirms kernel support, which is necessary but not sufficient; only the ping ladder in Steps 2 and 3 finds the real ceiling. That gap is wider than it used to be: a Pi 4 kernel that advertises 16347 will accept any value up to it, including several thousand bytes the link cannot actually carry. (Upstream detail: [raspberrypi/linux#5561](https://github.com/raspberrypi/linux/issues/5561).)
>
> Super Purist mode (Appendix 8) overrides these values with 1800 µs at any MTU. Its 10 Mbps link limits the supported formats to DSD64 and 32-bit, 96 kHz.
***
>
>
> ---
>
> ### ✅ Checkpoint: Verify Network Configuration
>
> If you were able to enable Jumbo frames support for your configuration, now is a good time to return to [**Appendix 5**](#18-appendix-5-system-health-checks) and run the universal **System Health Check** command on both the Host and the Target.
>
> ---

## 23. Appendix 10: Optional System Updates
This section provides guidance on applying updates to the Raspberry Pi hardware, AudioLinux operating system, and the Diretta software stack.

#### **Part 1:** Update the Raspberry Pi Bootloader (Optional)

Updating the Raspberry Pi bootloader (EEPROM) is not required and carries inherent risks. However, keeping the firmware current can offer advantages like lower operating temperatures and cleaner startup sequences due to continuous bug fixes provided by the Raspberry Pi Foundation.

*Warning: Ensure you only ever apply the correct firmware image to the corresponding board. Flashing a Raspberry Pi 4 with a Raspberry Pi 5 bootloader (or vice-versa) can result in severe negative consequences, up to and including permanently bricking the board.*

**Verify Current Bootloader Version**
Before beginning, SSH into both the Host and Target and run the following command to check your current bootloader release date. Note these dates so you can verify the update was successful later.

```bash
vcgencmd bootloader_version
```

*(Look for the date on the first line of the output).*

**Prepare the Update Media**
You will need a blank microSD card, an SD card reader, and the official Raspberry Pi Imager software installed on your workstation.

1. Open Raspberry Pi Imager. Click **CHOOSE DEVICE** and select the specific Raspberry Pi board you will be updating.

   ![Select Raspberry Pi 5 Device](images/01-rpi-dev.png)

2. Click **CHOOSE OS**, scroll down the list, and select **Misc utility images**.

   ![Select Misc Utility Images](images/02-rpi-misc.png)

3. Select **Bootloader**. *(Note: The menu will display the Pi family you selected in Step 1).*

   ![Select Bootloader for Pi 5 Family](images/03-rpi-bl.png)

4. Select **SD Card Boot**.

   ![Select SD Card Boot](images/04-rpi-sd.png)

5. Click **CHOOSE STORAGE**, select your blank microSD card, click **NEXT**, and write the image.

*Important: If your Target is a Raspberry Pi 5 and your Host is a Raspberry Pi 4 (or any mixed combination), you cannot reuse the same update card. You must return to your computer and flash a new update microSD card specifically for the second board type before proceeding.*

**Perform the Hardware Update**

1. Safely shut down both machines. Shut down the Target first, then the Host (`sudo poweroff`).
2. Disconnect the physical power cables from both units.
3. Remove the primary boot microSD cards from each unit and set them safely aside.
4. Carefully insert the freshly prepared update microSD card into the board (ensure the gold leads are facing the underside of the Raspberry Pi board).
5. Reconnect power to the board.
6. Watch the activity lights on the board. Wait until the green LED begins flashing rapidly at a steady, continuous pace (this usually takes about 10 seconds). The steady flashing indicates the EEPROM flash is complete.
7. Disconnect power from the board.
8. Remove the update microSD card and reinsert your original boot microSD card.
9. Reconnect power to the systems. **Power on the Host first, then the Target.**

Once the systems are fully booted and accessible, run the bootloader version check on each computer one more time to confirm the bootloader dates have advanced to the release date written by the Imager. If your Host and Target use different board types (e.g., RPi4 and RPi5), the versions will likely be different. That's fine.

```bash
vcgencmd bootloader_version
```

---

#### **Part 2:** Update AudioLinux and Diretta Software

The system update process requires a strict sequence to ensure the custom kernel, compilation toolchains, and ALSA daemon remain perfectly synchronized.

#### Now, proceed with the updates
1. Launch the AudioLinux configuration tool by typing `menu` at the command prompt.
2. Navigate to the **Install/Update menu** and select **UPDATE System**.
3. While still in the **Install/Update menu**, select **UPDATE menu**.
   *(Note: You will be required to enter the email address used for your AudioLinux purchase, along with the specific username and password provided by Piero for downloading the AudioLinux image).*
4. Select **SELECT/UPDATE kernel**. Choose the exact kernel version recommended previously in [**Step 4**](#44-run-system-and-menu-updates).
5. Re-apply the `motd` fix from [**Section 5.1**](#51-pre-configure-the-diretta-host) on the **Host**.
6. Re-apply the `sudoers` patch from [**Section 7.2**](#72-correct-sudoers-rule-precedence) on **both** the Target and the Host.
7. Reboot the Target first, followed by the Host. If you completed [**Appendix 9**](#22-appendix-9-optional-jumbo-frames-optimization), re-run all of it now, before continuing: a new kernel can carry a smaller MTU than the one you have configured, and until you do, large transfers over the link may hang and music may not play.
8. Once back online, re-run the "Configure Compatible Compiler Toolchain" script from [**Step 8**](#8-diretta-software-installation--configuration) on **both** the Target and the Host.
9. On the **Target**, run the Diretta Install/Update step detailed in [**Section 8.1**](#81-on-the-diretta-target).
10. On the **Host**, run the Diretta Install/Update step detailed in [**Section 8.2**](#82-on-the-diretta-host).
11. Reboot the Target first, followed by the Host.
>
>
> ---
>
> ### ✅ Checkpoint: System Health & Regression Testing
>
> After completing the update sequence, you must verify the stability of the audio pipeline to ensure no software or configuration regressions occurred during the upgrade.
>
> 1. Open Roon, wait for the network zone to return, and play at least a few seconds of music to verify the transport layer link and get the hardware counters moving.
> 2. SSH into the **Target** and temporarily revert to Standard Mode to allow diagnostic scripts to pass traffic cleanly over the wire:
>    ```bash
>    purist-mode --revert
>    ```
> 3. Run the universal **System Health Check** QA script from [**Appendix 5**](#18-appendix-5-system-health-checks) on **both** the Host and the Target.
> 4. Carefully verify the output and resolve any isolated thread affinity or priority issues caught by the script.
>
> ---

---

#### **Part 3:** Override USB Current Limits (Raspberry Pi 5 Only)

If you are utilizing a Raspberry Pi 5 and powering it with a premium third-party supply (e.g., iFi SilentPower iPower Elite 5V or a 5A-capable Linear Power Supply) rather than the official Raspberry Pi 27W or 45W USB-C supply, the Pi will default to a safe 5V/3A negotiation. This restricts the combined current draw across all four USB ports to 600mA.

While usually inconsequential for pure audio transports, if you know your power supply is capable of continuously delivering at least 5A at 5V, you can safely bypass this restriction.

**Run this command to append the override to your boot configuration:**

```bash
if ! grep -q "^usb_max_current_enable=" /boot/config.txt; then
  echo "usb_max_current_enable=1" | sudo tee -a /boot/config.txt
  sudo sync && sudo reboot
else
  echo "Optimization already present in /boot/config.txt. Skipping configuration."
fi
```
