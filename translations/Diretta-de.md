# Aufbau einer dedizierten Diretta-Verbindung mit AudioLinux auf dem Raspberry Pi

Dieser Leitfaden bietet eine umfassende Schritt-für-Schritt-Anleitung zur Konfiguration zweier Raspberry Pi-Geräte als dedizierter Diretta-Host und Diretta-Target. Dieses Setup verwendet eine direkte Ethernet-Punkt-zu-Punkt-Verbindung zwischen den beiden Geräten, um ein Höchstmaß an Netzwerkisolierung und Audioleistung zu gewährleisten.

Der **Diretta-Host** wird mit Ihrem Hauptnetzwerk verbunden (für den Zugriff auf Ihren Musikserver) und fungiert gleichzeitig als Gateway für das Target. Das **Diretta-Target** wird ausschließlich mit dem Host und Ihrem USB-DAC oder DDC verbunden.

## Versionsverwaltung

Ich bemühe mich, diesen Leitfaden mit dem aktuellen offiziellen AudioLinux-Download-Link von Piero kompatibel zu halten.

**Aktuelle Validierung:**
Diese Anweisungen wurden zuletzt mit **AudioLinux V5** getestet (Image: `audiolinux_pi4-pi5_550`, Menüversion: `561`).

**Ein Hinweis zu Updates:**
Da AudioLinux auf Arch (einem Rolling Release) basiert, zieht eine Neuinstallation immer die absolut neueste Software. Sobald Ihr System wunschgemäß läuft, haben Sie zwei Möglichkeiten:

1.  **Regelmäßig aktualisieren:** Verpflichten Sie sich, mindestens monatlich Updates durchzuführen, um kleine Fehler direkt nach ihrem Auftreten zu beheben.
2.  **Einfrieren (Empfohlen):** Wenn es großartig klingt, rühren Sie es nicht mehr an. Erstellen Sie ein Backup-Image und genießen Sie die Musik!

## Eine Einführung in die Referenz-Roon-Architektur

Willkommen zum definitiven Leitfaden für den Aufbau eines hochmodernen Roon-Streaming-Endpunkts. Obwohl AudioLinux auch andere Protokolle unterstützt, verwende ich für diesen Aufbau Roon als Beispiel. Sie können über das Menüsystem des Diretta-Hosts Unterstützung für andere Protokolle installieren, darunter HQPlayer, Audirvana, DLNA, AirPlay usw. Bevor wir in die schrittweisen Anweisungen eintauchen, ist es wichtig, das „Warum“ hinter diesem Projekt zu verstehen. Diese Einführung erklärt das Problem, das diese Architektur löst, warum sie vielen hochpreisigen kommerziellen Alternativen grundlegend überlegen ist und wie dieses DIY-Projekt einen direkten und lohnenden Weg darstellt, um die ultimative Klangqualität aus Ihrem Roon-System herauszuholen.

### Das Roon-Paradoxon: Ein mächtiges Erlebnis mit einem klanglichen Vorbehalt

Roon wird fast universell als das leistungsstärkste und ansprechendste Musikverwaltungssystem gefeiert. Seine umfangreichen Metadaten und die nahtlose Benutzererfahrung sind unübertroffen. Diese funktionale Überlegenheit wurde jedoch lange von einer beständigen Kritik aus einem lautstarken Teil der audiophilen Gemeinschaft begleitet: Die Klangqualität von Roon sei kompromittiert, oft beschrieben als „flach, stumpf und leblos“ im Vergleich zu anderen Playern.

Dieser „Roon-Klang“ ist kein Mythos und auch kein Fehler in Roons bit-perfekter Software. Es ist ein mögliches Symptom der leistungsstarken und ressourcenintensiven Natur von Roon. Der „rechenintensive“ Roon Core benötigt erhebliche Rechenleistung, was wiederum elektrisches Rauschen (RFI/EMI) erzeugt. Wenn der Computer, auf dem der Roon Core läuft, in unmittelbarer Nähe Ihres empfindlichen Digital-Analog-Wandlers (DAC) steht, kann dieses Rauschen die analoge Ausgangsstufe kontaminieren, Details verdecken, die Klangbühne verkleinern und der Musik ihre Lebendigkeit rauben.

---

### Mehr als nur „Symptombekämpfung“: Eine fundamentale Lösung

Roon Labs selbst plädiert für eine „Zwei-Geräte-Architektur“, um dieses primäre Problem zu lösen: Die Trennung des anspruchsvollen **Roon Core** von einem leichtgewichtigen Netzwerk-**Endpunkt** (auch Streaming-Transport genannt). Dies ist der richtige erste Schritt, da die schwere Rechenlast auf eine entfernte Maschine ausgelagert und deren Rauschen von Ihrem Audio-Rack isoliert wird.

Doch selbst in diesem überlegenen zweistufigen Design bleibt ein subtileres Problem bestehen. Standard-Netzwerkprotokolle, einschließlich Roons eigenem RAAT, liefern Audiodaten in intermittierenden „Bursts“ (Schüben). Dies zwingt die CPU des Endpunkts dazu, ihre Aktivität ständig hochzufahren, um diese Bursts zu verarbeiten, was zu schnellen Schwankungen in der Stromaufnahme führt. Diese Schwankungen erzeugen ihr eigenes niederfrequentes elektrisches Rauschen direkt am Endpunkt – jener Komponente, die Ihrem DAC am nächsten ist.

High-End-Audiohersteller versuchen, die *Symptome* dieses stoßweisen Datenverkehrs mit verschiedenen „Pflaster-Lösungen“ zu bekämpfen: massive lineare Netzteile, um die Stromspitzen besser zu bewältigen, Ultra-Low-Power-CPUs, um die Intensität der Spitzen zu minimieren, und zusätzliche Filterstufen, um das resultierende Rauschen zu bereinigen. Während diese Strategien helfen können, gehen sie nicht die Ursache des Rauschens an: die stoßweise Verarbeitung selbst.

Dieser Leitfaden präsentiert eine elegantere und dramatisch effektivere Lösung. Anstatt zu versuchen, das Rauschen nachträglich zu bereinigen, bauen wir eine Architektur, die verhindert, dass das Rauschen überhaupt erst entsteht.

---

### Die Drei-Stufen-Architektur: Roon + Diretta

Dieses Projekt entwickelt Roons empfohlenes Zwei-Gehäuse-Setup zu einem ultimativen dreistufigen System weiter, das mehrere, sich ergänzende Schichten der Isolierung bietet.

1.  **Stufe 1: Roon Core**: Ihr leistungsstarker Roon-Server läuft auf einer dedizierten Maschine, weit entfernt von Ihrem Hörraum. Er übernimmt die schwere Rechenarbeit, und sein elektrisches Rauschen bleibt von Ihrem Audiosystem isoliert.
2.  **Stufe 2: Diretta-Host**: Der erste Raspberry Pi in unserem Aufbau fungiert als **Diretta-Host**. Er verbindet sich mit Ihrem Hauptnetzwerk, empfängt den Audiostream vom Roon Core und sendet ihn in winzigen, präzise getakteten Segmenten weiter, wodurch die Stoßhaftigkeit des ursprünglichen Datenstroms eliminiert wird.
3.  **Stufe 3: Diretta-Target**: Der zweite Raspberry Pi, das **Diretta-Target**, verbindet sich *ausschließlich* über ein kurzes Ethernet-Kabel mit dem Host-Pi und schafft so eine galvanisch getrennte Punkt-zu-Punkt-Verbindung. Es empfängt die Audiodaten vom Host und verbindet sich per USB mit Ihrem DAC oder DDC.

### Was Diretta und AudioLinux bieten

Die Überlegenheit dieses Designs beruht auf zwei wichtigen Softwarekomponenten, die auf den Raspberry Pi-Geräten laufen:

* **AudioLinux**: Dies ist ein speziell für audiophile Zwecke entwickeltes Echtzeit-Betriebssystem. Im Gegensatz zu einem Allzweck-Betriebssystem ist es optimiert, um Prozessorlatenzen und System-„Jitter“ zu minimieren und so eine stabile, rauscharme Grundlage für unseren Endpunkt zu bieten.
* **Diretta**: Dieses Protokoll verändert, wie Audiodaten das Gerät erreichen, das mit Ihrem DAC verbunden ist. Gängige Protokolle wie Roons RAAT liefern Audio in Schüben: Bei 96 kHz trifft ein 62-kB-Schub in etwa einer halben Millisekunde ein, gefolgt von 50 bis 100 ms Stille. Beim „Host-Target“-Modell von Diretta sendet der Host in einem festen Intervall, etwa jede Millisekunde, ein kleines Paket, sodass das Target eine kleine, gleichmäßige Arbeitsmenge erledigt, statt zwischen Leerlauf und intensiven Schüben zu wechseln. Der Entwickler von Diretta begründet die Wirkung mit dem Strom statt mit der Spannung: Filter und Regler halten die Spannung einer Stromversorgung stabil, doch der Strom, den ein arbeitender Prozessor aufnimmt, schwankt weiterhin mit seiner Last, und zwar mit Frequenzen im Audioband, und fließt durch alles, was er mit der Audioschaltung teilt. Eine gleichmäßige Last glättet diesen Strom. In diesem Aufbau ist das Target ein separater Computer, sodass seine Stromschwankungen Ihren DAC nur über die Pfade erreichen können, die eine galvanische Trennung zwar abschwächt, aber nicht vollständig unterbrechen kann. Deshalb zielt der Rest dieser Anleitung darauf ab, das Target ruhig zu halten.

Die Kombination aus der physikalischen galvanischen Trennung durch die Ethernet-Punkt-zu-Punkt-Verbindung und der Eliminierung des Verarbeitungsrauschens durch das Diretta-Protokoll schafft einen extrem sauberen Signalweg zu Ihrem DAC – einen, der Lösungen, die viele tausend Euro kosten, übertreffen kann.

---

### Ein lohnender Weg zu klanglicher Exzellenz

Dieses Projekt ist mehr als nur eine technische Übung; es ist eine lohnende Möglichkeit, sich mit dem Hobby zu beschäftigen und die direkte Kontrolle über die Leistung Ihres Systems zu übernehmen. Durch den Bau dieser „Diretta-Bridge“ setzen Sie nicht einfach nur Komponenten zusammen; Sie implementieren eine hochmoderne Architektur, die die Kernherausforderungen der digitalen Audiowiedergabe direkt angeht. Sie werden ein tieferes Verständnis dafür gewinnen, worauf es bei der digitalen Wiedergabe wirklich ankommt, und mit einem Maß an Klarheit, Detailtreue und musikalischem Realismus von Roon belohnt, das Sie vielleicht nicht für möglich gehalten hätten.

Lassen Sie uns nun beginnen.

---

Wenn Sie sich in den USA befinden, müssen Sie mit etwa 320 $ rechnen (zuzüglich Steuern und Versand), um den Basisaufbau abzuschließen, der für die Evaluierung auf 44,1/48 kHz Wiedergabe beschränkt ist, sowie mit weiteren 100 €, um die Hi-Res-Wiedergabe freizuschalten (Preise können sich ändern):
- Hardware ($240)
- Ein Jahr AudioLinux-Abonnement ($79)
- Diretta-Target-Lizenz (€100)

## Inhaltsverzeichnis
1.  [Voraussetzungen](#1-voraussetzungen)
2.  [Vorbereitung des Installations-Images](#2-vorbereitung-des-installations-images)
3.  [Kernsystem-Konfiguration (Auf beiden Geräten durchführen)](#3-kernsystem-konfiguration-auf-beiden-geräten-durchführen)
4.  [System-Updates (Auf beiden Geräten durchführen)](#4-system-updates-auf-beiden-geräten-durchführen)
5.  [Punkt-zu-Punkt-Netzwerkkonfiguration](#5-punkt-zu-punkt-netzwerkkonfiguration)
6.  [Komfortabler und sicherer SSH-Zugriff](#6-komfortabler-und-sicherer-ssh-zugriff)
7.  [Allgemeine Systemoptimierungen](#7-allgemeine-systemoptimierungen)
8.  [Installation und Konfiguration der Diretta-Software](#8-installation-und-konfiguration-der-diretta-software)
9.  [Optionale Roon-Integration](#9-optionale-roon-integration)
10. [Optionale UPnP-Integration](#10-optionale-upnp-integration)
11. [Optionale NAA-Integration](#11-optionale-naa-integration)
12. [Optionale LMS-Integration](#12-optionale-lms-integration)
13. [Optionale AES-Integration](#13-optionale-aes-integration)
14. [Anhang 1: Optionale Lüftersteuerung für Argon ONE](#14-anhang-1-optionale-lüftersteuerung-für-argon-one)
15. [Anhang 2: Optionale IR-Fernbedienung](#15-anhang-2-optionale-ir-fernbedienung)
16. [Anhang 3: Optionaler Purist-Modus](#16-anhang-3-optionaler-purist-modus)
17. [Anhang 4: Optionale Web-Oberfläche zur Systemsteuerung](#17-anhang-4-optionale-web-oberfläche-zur-systemsteuerung)
18. [Anhang 5: System-Gesundheitschecks](#18-anhang-5-system-gesundheitschecks)
19. [Anhang 6: Optionales Echtzeit-Leistungstuning](#19-anhang-6-optionales-echtzeit-leistungstuning)
20. [Anhang 7: Optionale IRQ- und Thread-Optimierungen](#20-anhang-7-optionale-irq--und-thread-optimierungen)
21. [Anhang 8: Optionale puristische Netzwerkgeschwindigkeiten](#21-anhang-8-optionale-puristische-netzwerkgeschwindigkeiten)
22. [Anhang 9: Optionale Jumbo-Frames-Optimierung](#22-anhang-9-optionale-jumbo-frames-optimierung)
23. [Anhang 10: Optionale System-Updates](#23-anhang-10-optionale-system-updates)

---

### **Wie Sie diesen Leitfaden verwenden**

Dieser Leitfaden ist so einfach wie möglich gestaltet, um die manuelle Bearbeitung von Dateien auf ein Minimum zu reduzieren. Der primäre Arbeitsablauf besteht darin, Befehlsblöcke aus diesem Dokument direkt per **Copy & Paste** in ein Terminalfenster zu kopieren, das mit Ihren Raspberry Pi-Geräten verbunden ist.

Hier ist der Prozess, dem Sie für die meisten Schritte folgen werden:

1.  **Verbindung über SSH**: Sie verwenden einen SSH-Client auf Ihrem Hauptcomputer, um sich entweder auf dem **Diretta-Host** oder dem **Diretta-Target** anzumelden, wie in jedem Abschnitt angewiesen.
2.  **Befehl kopieren**: Fahren Sie in Ihrem Webbrowser mit der Maus über die obere rechte Ecke eines Befehlsblocks in diesem Leitfaden. Ein **Kopier-Symbol** wird angezeigt. Klicken Sie darauf, um den gesamten Block in Ihre Zwischenablage zu kopieren.
3.  **Einfügen und Ausführen**: Fügen Sie die kopierten Befehle in das richtige SSH-Terminalfenster ein und drücken Sie `Enter`.

Die Skripte und Befehle wurden sorgfältig geschrieben, um sicher zu sein und Fehler zu vermeiden, selbst wenn sie mehr als einmal ausgeführt werden. Durch Befolgen dieser Copy-and-Paste-Methode können Sie Tippfehler und Konfigurationsfehler vermeiden.

---

### Video-Walkthrough

Hier ist ein Link zu einer Reihe von kurzen Videos, die diesen Prozess veranschaulichen:

* [Diretta-Aufbau-Walkthrough mit zwei Raspberry Pi-Computern (Englisch)](https://youtube.com/playlist?list=PLMl09rJ6zKCk13V-IH_kRKW7FP8Q0_Fw0&si=u_E8rUEhgMiQ4NIb)

---

## 1. Voraussetzungen

### Hardware

Eine vollständige Stückliste finden Sie unten. Obwohl andere Teile ersetzt werden können, verbessert die Verwendung dieser spezifischen Komponenten die Chancen auf einen erfolgreichen Aufbau.

**Kernkomponenten (von [pishop.us](https://www.pishop.us/) oder einem ähnlichen Anbieter):**
* 2 x [Raspberry Pi 5/1GB](https://www.pishop.us/product/raspberry-pi-5-1gb/)
* 2 x [Flirc Raspberry Pi 5 Gehäuse](https://www.pishop.us/product/flirc-raspberry-pi-5-case/)
* 2 x [64 GB A2 microSDXC-Karte](https://www.bhphotovideo.com/c/product/1830849-REG/lexar_lmssipl064g_bnanu_64gb_silver_plus_microsdxc.html)
* 2 x [Raspberry Pi 45W USB-C Netzteil - Weiß](https://www.pishop.us/product/raspberry-pi-45w-usb-c-power-supply-white/)

**Erforderliche Netzwerkkomponenten:**
* 1 x [Plugable USB3 auf Ethernet-Adapter](https://www.amazon.com/dp/B00AQM8586) (für den Diretta-Host)
* 1 x [Kurzes CAT6 Ethernet-Patchkabel](https://www.amazon.com/Cable-Matters-Snagless-Ethernet-Internet/dp/B0B57S1G2Y) (für die Punkt-zu-Punkt-Verbindung)

**Optional, aber hilfreich für Zusammenbau und Fehlersuche:**
* 1 x [Kleines Schraubendreher-Set](https://www.amazon.com/dp/B01MFER4XH)
* 1 x [USB-Stick](https://www.amazon.com/Samsung-BAR-Plus-128GB-MUF-128BE4/dp/B07BPK3XWW)
* 1 x [Micro-HDMI auf Standard HDMI (A/M), 2m Kabel, Weiß](https://www.pishop.us/product/micro-hdmi-to-standard-hdmi-a-m-2m-cable-white/)
* 1 x [Offizielle Raspberry Pi Tastatur - Rot/Weiß](https://www.pishop.us/product/raspberry-pi-official-keyboard-red-white/)
* 1 x [Offizielle Raspberry Pi Maus - Rot/Weiß](https://www.pishop.us/product/raspberry-pi-official-mouse-red-white/)
* 1 x [Raspberry Pi Monitor - Rot/Weiß](https://www.pishop.us/product/raspberry-pi-monitor-red-white/)

**Optionale Upgrades:**
* 2 x [Argon ONE V3 Raspberry Pi 5 Gehäuse](https://www.amazon.com/Argon-ONE-V3-Raspberry-Case/dp/B0CNGSXGT2) (anstelle der Flirc-Gehäuse)
* 1 x [Argon IR Fernbedienung](https://www.amazon.com/Argon-Raspberry-Infrared-Batteries-Included/dp/B091F3XSF6) (um dem Diretta-Host Fernbedienungsfunktionen hinzuzufügen)
* 1 x [Flirc USB IR Empfänger](https://www.pishop.us/product/flirc-rpi-usb-xbmc-ir-remote-receiver/) (um die Argon IR Fernbedienung mit dem Diretta-Host in einem Flirc-Gehäuse zu verwenden)
* 1 x [Blue Jeans BJC CAT6a Belden Bonded Pairs 500 MHz](https://www.bluejeanscable.com/store/data-cables/index.htm) (für die Punkt-zu-Punkt-Verbindung zwischen Host und Target)
* 1 x [iFi SilentPower iPower Elite](https://www.amazon.com/gp/product/B08S622SM7) (um das Diretta-Target mit sauberem Strom zu versorgen)
* 1 x [iFi SilentPower Pulsar USB Kabel](https://www.silentpower.tech/products/pulsar-usb) (USB-Verbindung mit galvanischer Trennung)
* 1 x [DC 5,5mm x 2,1mm auf USB C Adapter](https://www.amazon.com/5-5mm-Adapter-Female-Convert-Connector/dp/B0CRB7N4GH) (benötigt, um den Stecker des iPower Elite an den USB-C-Stromeingang des Diretta-Targets anzupassen)
* 1 x [SMSL PO100 PRO DDC](https://www.amazon.com/dp/B0BLYVZCV5) (ein Digital-Digital-Wandler für DACs, denen ein guter USB-Eingang fehlt)
* 1 x [USB WLAN-Adapter](https://www.pishop.us/product/raspberry-pi-dual-band-5ghz-2-4ghz-usb-wifi-adapter-with-antenna/) (eine kabelgebundene Verbindung ist sehr zu bevorzugen und zuverlässiger. Falls das Verlegen eines Ethernet-Kabels in der Nähe Ihres Audiosystems jedoch unpraktisch ist, ersetzen Sie den Plugable USB-zu-Ethernet-Adapter durch diesen WLAN-Adapter)
* 1 x [Stromverteilerkabel](https://www.amazon.com/dp/B01K3ADXX2) (beide 45W-Netzteile in eine einzige Steckdose stecken)

**Erforderliche Audiokomponente:**
* 1 x USB DAC oder DDC

**Erforderliche Werkzeuge:**
* Laptop oder Desktop-PC mit Linux, macOS (iTerm2, https://iterm2.com/, empfohlen) oder Microsoft Windows mit [WSL2](https://learn.microsoft.com/en-us/windows/wsl/install)
* Ein SD- oder microSD-Kartenleser
* Ein HDMI-Fernseher oder Monitor und eine USB-Tastatur (optional, aber nützlich bei der Fehlersuche)

### Software- & Lizenzkosten

* **AudioLinux:** Eine „Unlimited“-Lizenz wird für Enthusiasten empfohlen und kostet derzeit **$158** (Preise können sich ändern). Für den Einstieg reicht jedoch ein Jahresabonnement für derzeit **$79**. Beide Optionen erlauben die Installation auf mehreren Geräten am selben Standort.
* **Diretta-Target:** Für die Hi-Res-Wiedergabe (höher als 48 kHz PCM) über das Diretta-Target-Gerät ist eine Lizenz erforderlich, die derzeit **€100** kostet.
    * Sie können das Diretta-Target mit 44,1/48-kHz-Streams über einen längeren Zeitraum evaluieren. Daher empfehle ich, während der Testphase die **Abtastratenkonvertierung** (Sample rate conversion) in Roon unter den **MUSE** DSP-Einstellungen zu nutzen, um alle Inhalte auf 44,1 kHz zu konvertieren. Wenn Sie zufrieden sind, kaufen Sie die Diretta-Target-Lizenz, um diese Einschränkung aufzuheben. Lassen Sie die Einstellungen zur Abtastratenkonvertierung aktiv, bis Sie die zweite E-Mail vom Diretta-Team erhalten, die bestätigt, dass Ihre Hardware in deren Datenbank aktiviert wurde.
    * **WICHTIG:** Diese Lizenz ist an die spezifische Hardware des Raspberry Pi gebunden, für den sie gekauft wurde. Es ist unerlässlich, dass Sie den abschließenden Lizenzierungsschritt auf genau der Hardware durchführen, die Sie dauerhaft verwenden möchten.
    * Diretta bietet unter Umständen einen einmaligen Lizenzersatz bei Hardwareausfall innerhalb der ersten zwei Jahre an (bitte überprüfen Sie die Bedingungen zum Zeitpunkt des Kaufs). Wenn Sie die Hardware aus einem anderen Grund wechseln, muss eine neue Lizenz erworben werden.

---

## 2. Vorbereitung des Installations-Images

1.  **Kauf und Download:** Erwerben Sie das AudioLinux-Image von der [offiziellen Website](https://www.audio-linux.com/). Sie erhalten in der Regel innerhalb von 24 Stunden nach dem Kauf per E-Mail einen Link zum Herunterladen der `.img.gz`- oder `.img.xz`-Datei.
2.  **Image flashen:** Verwenden Sie den [Raspberry Pi Imager](https://www.raspberrypi.com/software/), um das heruntergeladene AudioLinux-Image auf **beide** microSD-Karten zu schreiben.

---

## 3. Kernsystem-Konfiguration (Auf beiden Geräten durchführen)

Nach dem Flashen müssen Sie jeden Raspberry Pi einzeln konfigurieren, um Netzwerkkonflikte zu vermeiden.

Die Stückliste dieses Leitfadens verwendet einen Raspberry Pi 5 sowohl für das Diretta-Target (das Gerät, das mit Ihrem DAC verbunden ist) als auch für den Diretta-Host, doch die beiden Rollen sind hardwareunabhängig: Pi 4 zu Pi 4, Pi 4 zu Pi 5, Pi 5 zu Pi 4 und Pi 5 zu Pi 5 werden alle gleichermaßen unterstützt, und jede Kombination erreicht auf dem aktuellen LTS-Kernel dieselbe MTU-9000-Verbindung. Der einzige Unterschied liegt in [**Anhang 7**](#20-anhang-7-optionale-irq--und-thread-optimierungen): Auf einem Pi-4-Target verlagert er die USB-Verarbeitung auf die Audiokerne, der USB-Interrupt selbst bleibt jedoch auf Kern 0, weil die Hardware dieses Boards ihn nicht verschieben lässt. Compute-Module sind ungetestet. Sie werden zuerst den Host konfigurieren.

> **KRITISCHE WARNUNG:** Da beide Geräte mit dem exakt gleichen Image geflasht wurden, besitzen sie identische `machine-id`-Werte. Wenn Sie beide Geräte gleichzeitig einschalten, während sie mit demselben LAN verbunden sind, wird Ihr DHCP-Server ihnen wahrscheinlich dieselbe IP-Adresse zuweisen, was zu einem Netzwerkkonflikt führt.
>
> **Sie müssen den ersten Start und die Konfiguration für jedes Gerät nacheinander durchführen.**

1.  Legen Sie die microSD-Karte in den **ersten** Raspberry Pi ein, verbinden Sie ihn mit Ihrem Netzwerk und schalten Sie ihn ein. **Hinweis:** Wenn Sie das Argon-ONE-Gehäuse verwenden, hören Sie möglicherweise Lüftergeräusche. Keine Sorge. Sobald die Diretta-Einrichtung abgeschlossen ist, finden Sie in [Anhang 1](#14-anhang-1-optionale-lüftersteuerung-für-argon-one) eine Anleitung zur Behebung dieses Problems.
2.  Führen Sie **alle Schritte aus Abschnitt 3** für dieses erste Gerät durch.
3.  Sobald das erste Gerät mit seiner neuen, einzigartigen Konfiguration neu gestartet wurde, fahren Sie es herunter.
4.  Schalten Sie nun den **zweiten** Raspberry Pi ein und wiederholen Sie **alle Schritte aus Abschnitt 3** für ihn.

Bitte entnehmen Sie den standardmäßigen SSH-Benutzer und die sudo-/root-Passwörter Ihrem Kaufbeleg von AudioLinux. Notieren Sie sich diese, da Sie sie im Laufe dieses Prozesses noch oft benötigen werden.

Sie werden den SSH-Client auf Ihrem lokalen Computer verwenden, um sich während dieses Prozesses auf den RPi-Geräten anzumelden. Hierfür müssen Sie die IP-Adresse der RPis herausfinden, welche sich bei jedem Neustart ändern kann. Am einfachsten finden Sie diese Informationen in der Benutzeroberfläche oder App Ihres Heim-Routers, optional können Sie jedoch auch die App [fing](https://www.fing.com/app/) auf Ihrem Smartphone oder Tablet installieren.

Sobald Sie die IP-Adresse eines Ihrer RPis haben, verwenden Sie den SSH-Client auf Ihrem lokalen Computer, um sich wie folgt anzumelden. Notieren Sie sich den Beispiel-`ssh`-Befehl, da Sie im Verlauf dieser Anleitung ähnliche Befehle verwenden werden.
```bash
cmd=$(cat <<'EOT'
read -rp "Geben Sie die Adresse Ihres RPi ein und drücken Sie [Enter]: " RPi_IP_Address
echo 'Erinnerung: Das Standardpasswort befindet sich in Ihrer AudioLinux-E-Mail von Piero'
echo '$' ssh "audiolinux@${RPi_IP_Address}"
ssh -o StrictHostKeyChecking=accept-new "audiolinux@${RPi_IP_Address}"
EOT
)
bash -c "$cmd"
```

### 3.1. Die Machine ID neu generieren

Die `machine-id` is eine eindeutige Kennung für die Betriebssysteminstallation. Sie **muss** für jedes Gerät unterschiedlich sein.

```bash
echo ""
echo "Alte Machine-ID: $(cat /etc/machine-id)"
sudo rm /etc/machine-id
sudo systemd-machine-id-setup
echo "Neue Machine-ID: $(cat /etc/machine-id)"
```

### 3.2. Eindeutige Hostnamen setzen

Legen Sie für jedes Gerät einen eindeutigen Hostnamen fest, um sie leicht identifizieren zu können. **Hinweis:** Wenn dies nicht Ihr erster Aufbau nach dieser Anleitung ist und Sie bereits ein Diretta-Host/Target-Paar in Ihrem Netzwerk haben, sollten Sie für diesen neuen Diretta-Host einen anderen Namen wählen (z. B. `diretta-host2`), um diesen Teil zu vereinfachen. Dies erleichtert später den unabhängigen Zugriff auf beide Geräte.

**Auf Ihrem ERSTEN Gerät (dem zukünftigen Diretta-Host):**
```bash
# Auf dem Diretta-Host
sudo hostnamectl set-hostname diretta-host
```

**Auf Ihrem ZWEITEN Gerät (dem zukünftigen Diretta-Target):**
```bash
# Auf dem Diretta-Target
sudo hostnamectl set-hostname diretta-target
```

**Fahren Sie das Gerät an dieser Stelle herunter. Wiederholen Sie die [obigen Schritte](#3-kernsystem-konfiguration-auf-beiden-geräten-durchführen) für den zweiten Raspberry Pi.**
```bash
sudo sync && sudo poweroff
```

---

## 4. System-Updates (Auf beiden Geräten durchführen)

Für die Schritte in diesem Abschnitt ist es meist am effizientesten (und am wenigsten verwirrend), den gesamten Abschnitt 4 auf dem Diretta-Host abzuschließen und ihn dann auf dem Diretta-Target komplett zu wiederholen.

Jeder RPi hat nun eine eigene Machine-ID, sodass Sie beide jetzt einschalten können. Wenn Sie über zwei Netzwerkkabel verfügen, ist es praktischer, beide Geräte für die nächsten Schritte gleichzeitig mit Ihrem Heimnetzwerk zu verbinden, andernfalls können Sie nacheinander vorgehen. **Hinweis:** Ihr Router wird ihnen wahrscheinlich andere IP-Adressen zuweisen als beim ersten Login. Verwenden Sie für Ihre SSH-Befehle unbedingt die neue IP-Adresse. Hier ist eine Erinnerung:

```bash
cmd=$(cat <<'EOT'
read -rp "Geben Sie die (neue) Adresse Ihres RPi ein und drücken Sie [Enter]: " RPi_IP_Address
echo '$' ssh "audiolinux@${RPi_IP_Address}"
ssh -o StrictHostKeyChecking=accept-new "audiolinux@${RPi_IP_Address}"
EOT
)
bash -c "$cmd"
```

### 4.1. „Chrony“ installieren, um die Systemzeit zu aktualisieren

Die Systemzeit muss korrekt sein, bevor wir Updates installieren können. Da der Raspberry Pi keine Pufferbatterie (NVRAM) besitzt, muss die Uhrzeit bei jedem Systemstart neu eingestellt werden. Dies geschieht in der Regel über einen Netzwerkdienst. Dieses Skript stellt sicher, dass die Uhrzeit eingestellt wird und während des Betriebs des Computers korrekt bleibt.

```bash
sudo id
curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/setup_chrony.sh | sudo bash
sleep 5
chronyc sources
```

### 4.2. Zeitzone einstellen

```bash
cmd=$(cat <<'EOT'
clear
echo "Willkommen zur interaktiven Einrichtung der Zeitzone."
echo "Sie wählen zuerst eine Region und dann eine bestimmte Zeitzone aus."

# Dem Benutzer erlauben, eine Region auszuwählen
PS3="Bitte wählen Sie eine Nummer für Ihre Region: "

select region in $(timedatectl list-timezones | grep -F / | cut -d/ -f1 | sort -u); do
  if [[ -n "$region" ]]; then
    echo "Sie haben die Region ausgewählt: $region"
    break
  else
    echo "Ungültige Auswahl. Bitte versuchen Sie es erneut."
  fi
done

echo ""

# Dem Benutzer erlauben, eine Zeitzone innerhalb der Region auszuwählen
PS3="Bitte wählen Sie eine Nummer für Ihre Zeitzone: "

select timezone in $(timedatectl list-timezones | grep "^$region/"); do
  if [[ -n "$timezone" ]]; then
    echo "Sie haben die Zeitzone ausgewählt: $timezone"
    break
  else
    echo "Ungültige Auswahl. Bitte versuchen Sie es erneut."
  fi
done

# Die ausgewählte Zeitzone einstellen
echo
echo "Zeitzone wird auf ${timezone} eingestellt..."
sudo timedatectl set-timezone "$timezone"
echo "✅ Zeitzone wurde eingestellt."

# Die Änderung überprüfen
echo
echo "Aktuelle Systemzeit und Zeitzone:"
timedatectl status
EOT
)
bash -c "$cmd"
```

### 4.3. DNS-Utilities installieren
Installieren Sie das Paket `dnsutils`, damit das **Menü-Update** Zugriff auf den Befehl `dig` hat:
```bash
sudo pacman -S --noconfirm --needed dnsutils
```

### 4.4. System- und Menü-Updates ausführen

Nutzen Sie das AudioLinux-Menüsystem, um alle Updates durchzuführen. Halten Sie die E-Mail von Piero mit Ihren Zugangsdaten (Benutzername und Passwort) bereit. Diese werden für das Menü-Update benötigt. Die Abfrage nach **„your menu update user“** ist etwas verwirrend: Gefragt ist der Benutzername, den Sie zum Herunterladen des AudioLinux-Installations-Images verwendet haben.

1.  Führen Sie `menu` im Terminal aus.
2.  Wählen Sie **INSTALL/UPDATE menu**.
3.  Wählen Sie auf dem nächsten Bildschirm **UPDATE system**, folgen Sie den Anweisungen und warten Sie, bis der Vorgang abgeschlossen ist.
4.  Nachdem das System-Update abgeschlossen ist, wählen Sie auf demselben Bildschirm **UPDATE menu**, um die neueste Version der AudioLinux-Skripte zu erhalten. *Hinweis:* Sie benötigen die E-Mail-Adresse, mit der Sie AudioLinux erworben haben, sowie Ihren Download-Benutzernamen und Ihr Passwort. Das Menü zeigt weiterhin die alte Versionsnummer an, bis Sie es beenden und erneut öffnen.
5.  Wählen Sie **SELECT/Update kernel**. Wenn sich die Version neben „Your kernel“ von der nach „Audiolinux LTS RT LTO“ aufgeführten Version unterscheidet, wählen Sie Option 1, **Audiolinux LTS RT LTO (default)**, um den Kernel zu aktualisieren.
6.  Verlassen Sie das Menüsystem, um zum Terminal zurückzukehren.

### 4.5. Neustart
Starten Sie das System neu, um den Kernel und andere Updates zu laden:
```bash
sudo sync && sudo reboot
```

---

## 5. Punkt-zu-Punkt-Netzwerkkonfiguration

In diesem Abschnitt erstellen wir die Netzwerkkonfigurationsdateien, die die dedizierte private Verbindung aktivieren. Um eine physische Tastatur und einen Monitor (Konsolenzugriff) zu vermeiden, führen wir diese Schritte aus, während beide Geräte noch mit Ihrem Haupt-LAN verbunden und über SSH erreichbar sind.

Wenn Sie die Aktualisierung Ihres Diretta-Targets gerade abgeschlossen haben, klicken Sie [hier](https://github.com/dsnyder0pc/rpi-for-roon/blob/main/translations/Diretta-de.md#52-das-diretta-target-vorkonfigurieren), um zu den Schritten für die Punkt-zu-Punkt-Netzwerkkonfiguration des Targets zu springen.

---
> ### **Ein Hinweis zur Netzwerkkonfiguration: Warum keine einfache Bridge?**
>
> Benutzer, die mit AudioLinux vertraut sind, fragen sich vielleicht, warum dieser Leitfaden spezielle Skripte verwendet, um eine geroutete Punkt-zu-Punkt-Verbindung mit NAT zu konfigurieren, anstatt die einfachere Netzwerk-Bridge-Option zu nutzen, die im `menu`-System angeboten wird. Dies ist eine bewusste architektonische Entscheidung, um ein Höchstmaß an Netzwerkisolierung zu erreichen.
>
> * Eine **Netzwerk-Bridge** würde das Diretta-Target direkt in Ihr Haupt-LAN einbinden, wodurch es dem gesamten unbeteiligten Netzwerk-Broadcast- und Multicast-Verkehr ausgesetzt wäre.
> * Unser **geroutetes Setup** erstellt ein vollständig separates Subnetz hinter einer Firewall. Der Diretta-Host schützt das Target vor unnötigem Netzwerkverkehr und stellt sicher, dass der Prozessor des Targets nur den Audiostream verarbeitet. Dies minimiert die Systemaktivität und potenzielle elektrische Störungen, was das eigentliche Ziel dieser puristischen Architektur ist.
>
> Obwohl eine Bridge funktionell einfacher einzurichten ist, bietet die geroutete Methode durch maximale Isolierung eine theoretisch überlegene Grundlage für die Audioleistung.
---

### 5.1. Den Diretta-Host vorkonfigurieren

1.  **Netzwerkdateien erstellen:**
    Erstellen Sie die folgenden zwei Dateien auf dem **Diretta-Host**. Die Datei `end0.network` legt die statische IP für die zukünftige Punkt-zu-Punkt-Verbindung fest. Die Datei `usb-uplink.network` stellt sicher, dass der USB-Ethernet-Adapter weiterhin eine IP aus Ihrem Haupt-LAN bezieht.

    *Datei: `/etc/systemd/network/end0.network`*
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

    *Datei: `/etc/systemd/network/usb-uplink.network`*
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

    **Wichtig:** Entfernen Sie die alte en.network-Datei, falls vorhanden:
    ```bash
    # Die alte generische Netzwerkdatei entfernen, um Konflikte zu vermeiden.
    sudo rm -fv /etc/systemd/network/{en,enp,auto,eth}.network
    ```

    Fügen Sie einen Eintrag in `/etc/hosts` für das Diretta-Target hinzu:
    ```bash
    HOSTS_FILE="/etc/hosts"
    TARGET_IP="172.20.0.2"
    TARGET_HOST="diretta-target"

    # Einen Eintrag für das Diretta-Target hinzufügen, falls noch nicht vorhanden
    if ! grep -q "$TARGET_IP\s\+$TARGET_HOST" "$HOSTS_FILE"; then
      printf "%s\t%s target\n" "$TARGET_IP" "$TARGET_HOST" | sudo tee -a "$HOSTS_FILE"
    fi
    ```

2.  **IP-Weiterleitung aktivieren:**
    ```bash
    # Für die aktuelle Sitzung aktivieren
    sudo sysctl -w net.ipv4.ip_forward=1

    # Dauerhaft über Neustarts hinweg aktivieren
    echo "net.ipv4.ip_forward=1" | sudo tee /etc/sysctl.d/99-ip-forwarding.conf
    ```

3.  **Network Address Translation (NAT) konfigurieren:**
    ```bash
    # Sicherstellen, dass nft ist installiert
    sudo pacman -S --noconfirm --needed nftables

    # Firewall- und NAT-Regeln installieren
    cat <<'EOT' | sudo tee /etc/nftables.conf
    #!/usr/sbin/nft -f

    # Alle alten Regeln aus dem Speicher löschen
    flush ruleset

    # Eine IPv4-Tabelle namens 'my_table' erstellen
    table ip my_table {

        # === Regel 2: Portweiterleitung (DNAT) ===
        # Diese Kette klinkt sich in den 'prerouting'-Pfad für NAT ein
        chain prerouting {
            type nat hook prerouting priority dstnat;

            # Host-Port 5101 an Target-Port 172.20.0.2:5001 weiterleiten
            tcp dport 5101 dnat to 172.20.0.2:5001
        }

        # === Regel 3: Weitergeleiteten Verkehr erlauben (FILTER) ===
        # Diese Kette klinkt sich in den 'forward'-Pfad für Paketfilterung ein
        chain forward {
            type filter hook forward priority 0;

            # Standardmäßig allen weitergeleiteten Verkehr blockieren
            policy drop;

            # Verbindungen erlauben, die bereits aufgebaut oder verwandt sind
            ct state established,related accept

            # Neuen Verkehr erlauben, der Ihrer Portweiterleitungsregel entspricht
            ip daddr 172.20.0.2 tcp dport 5001 ct state new accept

            # Allen anderen neuen Verkehr aus dem Target-Subnetz erlauben
            ip saddr 172.20.0.0/24 accept
        }

        # === Regel 1: Internetzugang (MASQUERADE) ===
        # Diese Kette klinkt sich in den 'postrouting'-Pfad für NAT ein
        chain postrouting {
            type nat hook postrouting priority 100;

            # Verkehr aus Ihrem Subnetz maskieren (NAT), der
            # über Schnittstellen ausgeht, die mit 'enp', 'enu' oder 'wlp' beginnen
            ip saddr 172.20.0.0/24 oifname "enp*" masquerade
            ip saddr 172.20.0.0/24 oifname "enu*" masquerade
            ip saddr 172.20.0.0/24 oifname "wlp*" masquerade
        }
    }
    EOT

    # Den alten iptables-Dienst stoppen und deaktivieren, falls vorhanden (2>/dev/null unterdrückt Fehler, falls nicht vorhanden)
    sudo systemctl disable --now iptables.service 2>/dev/null
    sudo rm /etc/iptables/iptables.rules 2>/dev/null

    # Regeln über nft aktivieren und anwenden
    sudo systemctl enable --now nftables.service
    ```

4.  **Den Plugable USB-zu-Ethernet-Adapter konfigurieren**

    Der Standard-USB-Treiber unterstützt nicht alle Funktionen des Plugable-Ethernet-Adapters. Für eine zuverlässige Leistung müssen wir dem Kernel-Gerätemanager mitteilen, wie das Gerät beim Einstecken zu behandeln ist:
    ```bash
    cat <<'EOT' | sudo tee /etc/udev/rules.d/99-ax88179a.rules
    ACTION=="add", SUBSYSTEM=="usb", ATTR{idVendor}=="0b95", ATTR{idProduct}=="1790", ATTR{bConfigurationValue}!="1", ATTR{bConfigurationValue}="1"
    EOT
    sudo udevadm control --reload-rules
    ```

    Gelegentlich bleibt der Adapter beim Booten des Hosts auch ohne Verbindung hängen, sodass der Host nicht im Netzwerk erreichbar ist, bis das LAN-Kabel neu eingesteckt wird. Dieser Dienst prüft die Verbindung nach jedem Booten und startet sie bei Bedarf neu. Bei einer funktionierenden Verbindung tut er nichts:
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

5.  **Das `update_motd.sh`-Skript reparieren**

    Das Skript, das das Login-Banner (`/etc/motd`) aktualisiert, kommt mit zwei Netzwerkschnittstellen nicht richtig zurecht. Dies verhindert, dass der Login-Bildschirm nach dem Neustart mit falschen IP-Adressen überflutet wird. Das folgende neue Skript behebt dieses Problem.
    ```bash
    [ -f /opt/scripts/update/update_motd.sh.dist ] || \
    sudo mv /opt/scripts/update/update_motd.sh /opt/scripts/update/update_motd.sh.dist
    curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/update_motd.sh
    sudo install -m 0755 update_motd.sh /opt/scripts/update/
    rm update_motd.sh
    ```

    Schalten Sie schließlich den Host aus:
    ```bash
    sudo sync && sudo poweroff
    ```

### 5.2. Das Diretta-Target vorkonfigurieren

**Hinweis:** Wenn Sie [Schritt 4](#4-system-updates-auf-beiden-geräten-durchführen) auf dem Diretta-Target noch nicht durchgeführt haben, tun Sie das [jetzt](#4-system-updates-auf-beiden-geräten-durchführen) und kehren Sie dann hierher zurück.

Erstellen Sie auf dem **Diretta-Target** die Datei `end0.network`. Dies konfiguriert seine statische IP und weist es an, den Diretta-Host als Gateway für den gesamten Internetverkehr zu verwenden.

*Datei: `/etc/systemd/network/end0.network`*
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

**Wichtig:** Entfernen Sie die alte en.network-Datei, falls vorhanden:
```bash
# Die alte generische Netzwerkdatei entfernen, um Konflikte zu vermeiden.
sudo rm -fv /etc/systemd/network/{en,auto,eth}.network
```

Fügen Sie einen Eintrag in `/etc/hosts` für den Diretta-Host hinzu. **Hinweis:** Selbst wenn Sie einen anderen Netzwerknamen für Ihren Diretta-Host gewählt haben, ist es am besten, wenn das Diretta-Target Ihren Host als `diretta-host` kennt.
```bash
HOSTS_FILE="/etc/hosts"
HOST_IP="172.20.0.1"
HOST_NAME="diretta-host"

# Einen Eintrag für den Diretta-Host hinzufügen, falls noch nicht vorhanden
if ! grep -q "$HOST_IP\s\+$HOST_NAME" "$HOSTS_FILE"; then
  printf "%s\t%s host\n" "$HOST_IP" "$HOST_NAME" | sudo tee -a "$HOSTS_FILE"
fi
```

> ---
> ### ⚠️ Kritische Topologie-Warnung: Filterplatzierung nur vorgeschaltet (Upstream)
>
> Falls Sie planen, dieses Projekt mit LAN-Regeneratoren, galvanischen Isolatoren oder Filtern (wie dem StackAudio SmoothLAN, iFi SilentPower LAN iSilencer oder LAN iPurifier Pro) zu erweitern, **müssen diese dem Diretta-Host vorgeschaltet werden** (zwischen Ihrem Haupt-Netzwerk-Switch/Router und dem USB-zu-Ethernet-Adapter des Hosts).
>
> **Platzieren Sie niemals einen Netzwerkfilter oder ein aktives Reclocking-Gerät auf der Direktverbindung (Punkt-zu-Punkt) zwischen dem Host und dem Target.** Dies verschlechtert fast immer die Audioleistung und kann zu schwerwiegenden Verbindungsstörungen führen.
>
> * **Das Haupt-LAN ist die primäre Rauschquelle:** Die Verbindung von Ihrem Heimrouter oder Haupt-Switch ist mit elektromagnetischen Störungen (EMI), Hochfrequenzstörungen (RFI) und unnötigem Broadcast-Verkehr überflutet. Ein Regenerator *vor* dem Host filtert diese digitale Verschmutzung an der Grenze heraus. Der Host verarbeitet dann einen sauberen Datenstrom, wodurch seine eigene CPU-Last, Stromschwankungen und thermisches Rauschen auf einem absoluten Minimum gehalten werden.
> * **Erhalt des Layer-2-Timings:** Das Einfügen eines aktiven Geräts in die direkte Punkt-zu-Punkt-Brücke stört die extrem engen Timing-Vorgaben von Diretta (`CycleTime` und `syncBufferCount`). Dies beeinträchtigt die präzise Zustellung der Layer-2-Frames, was zu klanglichen Einbußen, Latenzaritfakten oder einem vollständigen Scheitern des Targets bei der Aushandlung von Netzwerkgeschwindigkeitsänderungen führt.
> * **Das Prinzip der kaskadierten Isolierung:** Echte Isolierung wird in Schichten aufgebaut, um Ihren empfindlichen DAC vollständig vom Heimnetzwerk zu entkoppeln:
>   * **Hauptnetzwerk** → `[ LAN-Filter/Regenerator ]` → **Diretta-Host** *(Isoliert den Host vom Heimnetzwerk)*
>   * **Diretta-Host** → `[ Dediziertes Ethernet-Kabel ]` → **Diretta-Target** *(Isoliert durch die Punkt-zu-Punkt-Verbindung und den Protokoll-Stack)*
> ---

### 5.3. Änderung der physischen Verbindung

> **Warnung:** Überprüfen Sie den Inhalt der soeben erstellten Dateien sorgfältig. Ein Tippfehler könnte ein Gerät nach dem Neustart unerreichbar machen, was eine Konsolensitzung oder ein erneutes Flashen der SD-Karte zur Behebung erfordern würde.

1.  Sobald Sie die Dateien überprüft haben, fahren Sie **beide** Geräte sauber herunter:
    ```bash
    sudo sync && sudo poweroff
    ```
2.  Trennen Sie beide Geräte von Ihrem Haupt-LAN-Switch/Router.
3.  Verbinden Sie den **integrierten Ethernet-Anschluss** des Diretta-Hosts direkt mit dem **integrierten Ethernet-Anschluss** des Diretta-Targets über ein einziges Ethernet-Kabel.
4.  Stecken Sie den **USB-zu-Ethernet-Adapter** in einen der blauen USB-3.0-Anschlüsse des Diretta-Host-Computers.
5.  Verbinden Sie den **USB-zu-Ethernet-Adapter** des Diretta-Hosts mit Ihrem Haupt-LAN-Switch/Router.
6.  Schalten Sie beide Geräte ein.

Nach dem Booten verwenden sie automatisch die neuen Netzwerkkonfigurationen. **Hinweis:** Die IP-Adresse Ihres Diretta-Hosts hat sich wahrscheinlich geändert, da er nun über den USB-zu-Ethernet-Adapter mit Ihrem Heimnetzwerk verbunden ist. Sie müssen die neue Adresse in der Web-Oberfläche Ihres Routers oder der Fing-App ermitteln. Diese sollte ab jetzt stabil bleiben.

```bash
cmd=$(cat <<'EOT'
read -rp "Geben Sie die endgültige Adresse Ihres Diretta-Hosts ein und drücken Sie [Enter]: " RPi_IP_Address
echo '$' ssh "audiolinux@${RPi_IP_Address}"
ssh -o StrictHostKeyChecking=accept-new "audiolinux@${RPi_IP_Address}"
EOT
)
bash -c "$cmd"
```

Sie sollten nun in der Lage sein, das Target vom Host aus anzupingen:
```bash
echo ""
echo "\$ ping -c 3 172.20.0.2"
ping -c 3 172.20.0.2
```

Zudem sollten Sie sich vom Host aus auf dem Target einloggen können:
```bash
echo ""
echo "\$ ssh target"
ssh -o StrictHostKeyChecking=accept-new target
```

Versuchen wir nun vom Target aus einen Host im Internet anzupingen, um zu überprüfen, ob die Verbindung funktioniert:
```bash
echo ""
echo "\$ ping -c 3 one.one.one.one"
ping -c 3 one.one.one.one
```

---

## 6. Komfortabler und sicherer SSH-Zugriff

### 6.1. Die `ProxyJump`-Anforderung

Da das Netzwerk nun konfiguriert ist, befindet sich das **Diretta-Target** in einem isolierten Netzwerk (`172.20.0.0/24`) und kann von Ihrem Haupt-LAN aus nicht direkt erreicht werden. Der Zugriff ist nur über einen „Sprung“ (Jump) durch den **Diretta-Host** möglich.

Die `ProxyJump`-Direktive in Ihrer lokalen SSH-Konfiguration ist die standardmäßige und erforderliche Methode, um dies zu erreichen.

1.  Führen Sie diesen Befehl auf Ihrem lokalen Computer aus (nicht auf dem Raspberry Pi). Sie werden nach der IP-Adresse des Diretta-Hosts gefragt, und das Skript gibt anschließend den genauen Konfigurationsblock aus, den Sie benötigen.
```bash
cmd=$(cat <<'EOT'
clear
# --- Interaktives SSH-Alias-Setup-Skript ---

SSH_CONFIG_FILE="$HOME/.ssh/config"
SSH_DIR="$HOME/.ssh"

# --- Sicherstellen, dass das .ssh-Verzeichnis und die Konfigurationsdatei mit den richtigen Berechtigungen existieren ---
mkdir -p "$SSH_DIR"
chmod 0700 "$SSH_DIR"
touch "$SSH_CONFIG_FILE"
chmod 0600 "$SSH_CONFIG_FILE"

# --- Den empfohlenen Block für globale Einstellungen definieren ---
GLOBAL_SETTINGS=$(cat <<'EOF'
# --- Empfohlene globale SSH-Einstellungen ---
Host *
    AddKeysToAgent yes
    IdentityFile ~/.ssh/id_ed25519

EOF
)

# --- Globale Einstellungen voranstellen, falls sie noch nicht existieren ---
if ! grep -q "AddKeysToAgent yes" "$SSH_CONFIG_FILE"; then
  echo "✅ Empfohlene globale SSH-Einstellungen werden hinzugefügt..."
  # Eine temporäre Datei verwenden, um die Einstellungen voranzustellen
  echo "$GLOBAL_SETTINGS" | cat - "$SSH_CONFIG_FILE" > temp_ssh_config && mv temp_ssh_config "$SSH_CONFIG_FILE"
else
  echo "✅ Empfohlene globale SSH-Einstellungen sind bereits vorhanden. Keine Änderungen vorgenommen."
fi

# --- Diretta-spezifische Host-Konfigurationen hinzufügen ---
if grep -q "Host diretta-host" "$SSH_CONFIG_FILE"; then
  echo "✅ SSH-Konfiguration für 'diretta-host' ist bereits vorhanden. Keine Änderungen vorgenommen."
else
  read -rp "Geben Sie die LAN-IP-Adresse Ihres Diretta-Hosts ein und drücken Sie [Enter]: " Diretta_Host_IP

  # Die neue Konfiguration zur besseren Übersichtlichkeit mittels Heredoc anhängen
  cat <<EOT_HOSTS >> "$SSH_CONFIG_FILE"

# --- Diretta-Konfiguration (durch Skript hinzugefügt) ---
Host diretta-host host
    HostName ${Diretta_Host_IP}
    User audiolinux

Host diretta-target target
    HostName 172.20.0.2
    User audiolinux
    ProxyJump diretta-host
EOT_HOSTS

  echo "✅ SSH-Konfiguration für 'diretta-host' und 'diretta-target' wurde hinzugefügt."
fi

# --- StrictHostKeyChecking aus älteren Versionen dieser Anleitung bereinigen ---
# Dies ist mit dem empfohlenen SSH-Schlüssel-Setup nicht mehr erforderlich
if command -v sed >/dev/null; then
    sed -i.bak -e '/StrictHostKeyChecking/d' "$SSH_CONFIG_FILE"
    # Eventuell verbliebene Leerzeilen entfernen
    sed -i.bak -e '/^$/N;/^\n$/D' "$SSH_CONFIG_FILE"
    rm -f "${SSH_CONFIG_FILE}.bak"
fi

echo ""
echo "--- Ihre ~/.ssh/config-Datei enthält jetzt: ---"
cat "$SSH_CONFIG_FILE"
EOT
)
bash -c "$cmd"
```

2.  **Verbindung überprüfen:**

Sie sollten nun in der Lage sein, sich über die neuen Aliase mit beiden Geräten zu verbinden. Testen Sie die Verbindung mit folgenden Befehlen:

**Um sich auf dem Diretta-Host einzuloggen:**
```bash
ssh -o StrictHostKeyChecking=accept-new diretta-host
```

Geben Sie `exit` ein, um sich abzumelden.

**Um sich auf dem Diretta-Target einzuloggen:** _(Sie werden zweimal nach dem Passwort gefragt)_
```bash
ssh -o StrictHostKeyChecking=accept-new diretta-target
```
**Hinweis:** Sie werden einmal für den diretta-host (die Jumpbox) und ein zweites Mal für das diretta-target selbst nach dem Passwort gefragt. Der nächste Abschnitt ersetzt dies durch eine nahtlose schlüsselbasierte Authentifizierung.

**Hinweis:** Sie können kurz `ssh host` und `ssh target` verwenden.

### 6.2. Empfohlen: Sichere Authentifizierung mit SSH-Schlüsseln

Obwohl Sie Passwörter verwenden können, ist die schlüsselbasierte Authentifizierung die sicherste und bequemste Methode. Unsere SSH-Konfiguration automatisiert den Großteil dieses Prozesses. Nach einer einmaligen Einrichtung können Sie sich sicher und ohne Passworteingabe sowohl auf dem Host als auch auf dem Target einloggen.

**Auf Ihrem lokalen Computer:**

1.  **Einen SSH-Schlüssel erstellen (falls Sie noch keinen haben):**
    Es wird empfohlen, einen modernen Algorithmus wie `ed25519` zu verwenden. Geben Sie bei der Aufforderung eine sichere, einprägsame **Passphrase** ein. Dies ist nicht Ihr Login-Passwort, sondern ein Passwort, das Ihre private Schlüsseldatei schützt.

    ```bash
    ssh-keygen -t ed25519 -C "audiolinux"
    ```

2.  **Ihren öffentlichen Schlüssel auf die Geräte kopieren:**
    Diese Befehle übertragen Ihren Schlüssel sicher auf die Geräte. Der erste Befehl fragt nach dem Passwort des Diretta-Hosts. Da die Verbindung zum Host dadurch passwortlos wird, fragt der zweite Befehl nur noch nach dem Passwort des Diretta-Targets.

    ```bash
    echo ""
    ssh-copy-id diretta-host
    echo ""
    ssh-copy-id diretta-target
    ```

3.  **Sicher einloggen:**
    Sie können sich nun per SSH auf Ihren Geräten einloggen. Beim ersten Verbindungsaufbau zu jedem Gerät werden Sie nach der in Schritt 1 erstellten **Passphrase** gefragt.

    ```bash
    ssh diretta-host
    ```

      * **Unter Linux:** Dank der Einstellung `AddKeysToAgent yes` wird Ihr Schlüssel für Ihre aktuelle Terminal-Sitzung zum SSH-Agenten hinzugefügt. Sie werden erst wieder nach der Passphrase gefragt, wenn Sie das System neu starten oder eine neue Login-Sitzung beginnen.

---

### (Optional) Für ein besseres Linux-Erlebnis

Wenn Sie Linux nutzen und möchten, dass Ihre SSH-Passphrase über Neustarts hinweg erhalten bleibt (ähnlich wie unter macOS), wird die Installation von `keychain` dringend empfohlen.

  * **Keychain installieren (Ubuntu/Debian):**

    ```bash
    sudo apt update && sudo apt install keychain
    ```

  * **Ihre Shell konfigurieren:** Fügen Sie die folgende Zeile in Ihre `~/.bashrc` (oder `~/.zshrc`, `~/.profile` etc.) ein, um `keychain` beim Öffnen eines Terminals zu starten. Sie werden dann nur einmal beim ersten Terminalstart nach einem Neustart nach der Passphrase gefragt.

    ```bash
    eval "$(keychain --eval --quiet id_ed25519)"
    ```

  * Laden Sie Ihre Shell neu, indem Sie ein neues Terminal öffnen oder den Befehl `source ~/.bashrc` ausführen.

Sie können sich nun ohne Passworteingabe per SSH auf beiden Geräten einloggen (`ssh diretta-host`, `ssh diretta-target`), sicher authentifiziert durch Ihren SSH-Schlüssel.

---

## 7. Allgemeine Systemoptimierungen

Bitte führen Sie diese Schritte auf _beiden_ Computern (Diretta-Host und -Target) aus. Wenn Sie später ein `menu`-Update durchführen, müssen Sie den `sudoers`-Fix erneut anwenden.

### 7.1. Den Systemd-Status „Degraded“ beheben

Bei einer frischen AudioLinux-Installation wird der Systemstatus oft als `degraded` (beeinträchtigt) gemeldet. Dies wird meist durch eine harmlose Inkonsistenz zwischen den Gruppendateien des Systems (`/etc/group` and `/etc/gshadow`) verursacht. Der folgende Befehl synchronisiert diese Dateien sicher, was den fehlgeschlagenen `shadow.service` behebt und für einen sauberen Systemzustand sorgt.

```bash
sudo grpconv
```

### 7.2. Die Priorität der `sudoers`-Regeln korrigieren

Eine Standardregel in der Hauptdatei `/etc/sudoers` kann manchmal spezifischere Regeln überschreiben, die für das Web-UI und andere Funktionen benötigt werden. Dies kann dazu führen, dass Befehle, die passwortlos ausgeführt werden sollten, fälschlicherweise nach einem Passwort verlangen.

Das folgende Skript korrigiert die Reihenfolge der Regeln in der Datei `/etc/sudoers` auf sichere Weise, um sicherzustellen, dass spezifische Ausnahmen korrekt verarbeitet werden. Das Skript nimmt Änderungen nur vor, wenn es die falsche Reihenfolge erkennt.

```bash
curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/fix-sudoers-order.sh | sudo bash
```

### 7.3. Bootzeit optimieren
Um eine lange Verzögerung beim Booten zu verhindern, während das System auf eine Netzwerkverbindung wartet, deaktivieren wir den Dienst „wait-online“.
```bash
# Den Netzwerk-Wartedienst deaktivieren, um lange Bootverzögerungen zu verhindern
sudo systemctl disable systemd-networkd-wait-online.service

# Ein Override erstellen, damit das MOTD-Skript auf eine Standardroute wartet
sudo mkdir -p /etc/systemd/system/update_motd.service.d
cat <<'EOT' | sudo tee /etc/systemd/system/update_motd.service.d/wait-for-ip.conf
[Service]
ExecStartPre=/bin/sh -c "while [ -z \"$(ip route show default)\" ]; do sleep 0.5; done"
EOT
```

### 7.4. Das Reparaturskript erstellen
Das Standardverhalten von Arch Linux besteht darin, das /boot-Dateisystem in einem unsauberen Zustand zu hinterlassen, wenn der Computer nicht ordnungsgemäß heruntergefahren wird. Dies ist normalerweise unbedenklich, führt jedoch manchmal zu einer Race-Condition beim Aufbau unseres privaten Netzwerks. Zudem neigen Benutzer dazu, diese Geräte einfach vom Strom zu trennen, ohne sie vorher herunterzufahren. Um dem entgegenzuwirken, fügen wir ein Workaround-Skript hinzu, welches das /boot-Dateisystem (das nur bei Software-Updates geändert wird) sauber hält.

Dieses Skript kann sowohl automatisch beim Booten als auch manuell auf einem laufenden System sicher ausgeführt werden.
```bash
curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/check-and-repair-boot.sh
sudo install -m 0755 check-and-repair-boot.sh /usr/local/sbin/
rm check-and-repair-boot.sh
```

### 7.5. Die `systemd`-Servicedatei erstellen und den Dienst aktivieren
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

### 7.6. Festplatten-I/O minimieren
Ändern Sie `#Storage=auto` in `Storage=volatile` in der Datei `/etc/systemd/journald.conf`
```bash
sudo sed -i 's/^#Storage=auto/Storage=volatile/' /etc/systemd/journald.conf
```

### 7.7. Neustart
Starten Sie neu (zuerst das Target, dann den Host), um den Status der Shadow-Dienste zu aktualisieren:
```bash
sudo sync && sudo reboot
```

---

## 8. Installation und Konfiguration der Diretta-Software

### 8.1. Auf dem Diretta-Target

1.  Schließen Sie Ihren USB-DAC an einen der schwarzen USB-2.0-Anschlüsse des **Diretta-Targets** an und stellen Sie sicher, dass der DAC eingeschaltet ist.
2.  Verbinden Sie sich per SSH mit dem Target: `ssh diretta-target`.
3.  Kompatible Compiler-Toolchain konfigurieren
    ```bash
    curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/setup_diretta_compiler.sh | sudo bash
    ```
4.  Führen Sie `menu` aus.
5.  Wählen Sie **AUDIO CONFIGURATION menu**.
6.  Wählen Sie **DIRETTA target installation/configuration**. Sie sehen folgendes Menü:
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
7.  Sie sollten diese Aktionen nacheinander ausführen:
    * Wählen Sie **1) Install/update**, um die Software zu installieren (bestätigen Sie alle Abfragen mit „Y“).
    * Wählen Sie **2) Enable/Disable Diretta Target** und aktivieren Sie es.
    * Wählen Sie **3) Configure Audio card**. Das System listet Ihre verfügbaren Audiogeräte auf. Geben Sie die Kartennummer ein, die Ihrem USB-DAC entspricht.
        ```text
        ?3
        This option will set DIRETTA target to use a specific card
        Your available cards are:

        card 0: AUDIO [SMSL USB AUDIO], device 0: USB Audio [USB Audio]

        Please type the card number (0,1,2...) you want to use:
        ?0
        ```
    * Wählen Sie **4) Edit configuration**. Ändern Sie `AlsaLatency=10` auf beiden Boards in `AlsaLatency=40`. Der Standardwert ist zu niedrig; 40 gibt dem DAC vier Perioden zu je 10 ms, was bei jeder gängigen PCM-Rate eine ganze Zahl von Samples ergibt. Setzen Sie außerdem `VolumeCtl=enable`. Wenn Ihr DAC eine Hardware-Lautstärkeregelung hat, wie viele DACs mit ESS-Chip, kann Ihr Mediaplayer sie damit nutzen, sofern er das unterstützt; bei anderen DACs bewirkt die Einstellung nichts.
    * Wählen Sie **6) License**. Das System spielt hochauflösendes Audio (mehr als 48 kHz PCM) 6 Minuten lang im Testmodus ab. Folgen Sie dem Link auf dem Bildschirm und den Anweisungen, um Ihre vollständige Lizenz für Hi-Res-Unterstützung zu erwerben und anzuwenden. Dies erfordert den in Schritt 5 konfigurierten Internetzugang.
    Das folgende Beispiel stammt von einem nicht lizenzierten Target. Sobald die Lizenz angewendet ist, erscheint anstelle des Links das Wort `valid`.
        ```text
        Without license DIRETTA Target will work for 6 min.
        If you see a link, you can use it to purchase a license
        If you see instead the word 'valid' the license has been correctly applied
        Please wait a few seconds...

        end0 88:a2:9e:8b:03:83 https://license.diretta.link/app-buy?hash=20f451f1f2561589ef8b28d7f30edf7afd99c7cdab3cccd404bac1c7fc508a19&vender=Audlinux&mac=88a29e8b0383


        The license will be applied at the next DIRETTA target start
        Press any key to continue
        ```
    * Wählen Sie **8) Exit**. Folgen Sie den Anweisungen, um zum Terminal zurückzukehren.

### 8.2. Auf dem Diretta-Host

1.  Verbinden Sie sich per SSH mit dem Host: `ssh diretta-host`.

2.  Kompatible Compiler-Toolchain konfigurieren
    ```bash
    curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/setup_diretta_compiler.sh | sudo bash
    ```

3.  Führen Sie `menu` aus.

4.  Wählen Sie **AUDIO CONFIGURATION menu**.

5.  Wählen Sie **DIRETTA host installation/configuration**. Sie sehen folgendes Menü:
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

6.  Sie sollten diese Aktionen nacheinander ausführen:
    * Wählen Sie **1) Install/update**, um die Software zu installieren (bestätigen Sie alle Abfragen mit „Y“). *(Hinweis: Möglicherweise sehen Sie `error: package 'lld' was not found`. Keine Sorge, dies wird durch die Installation automatisch korrigiert)*
    * Wählen Sie **2) Enable/Disable Diretta daemon** und aktivieren Sie ihn.
    * Wählen Sie **3) Set Ethernet interface**. Es ist wichtig, `end0` auszuwählen, also die Schnittstelle für die Punkt-zu-Punkt-Verbindung.
        ```text
        ?3
        Your available Ethernet interfaces are: end0  enu1
        Please type the name of your preferred interface:
        end0
        ```
    * Wählen Sie **4) Edit configuration** nur, wenn Sie erweiterte Änderungen vornehmen möchten. Die vorherigen Schritte sollten ausreichen; hier sind jedoch einige optimierte Einstellungen, die Sie ausprobieren können:
        ```text
        TargetProfileLimitTime=0
        InfoCycle=80000
        FlexCycle=disable
        CycleTime=800
        Debug=stdout
        periodSizeMin=2048
        syncBufferCount=8
        ```

    * Wenn Sie nur die oben genannten optimierten Parameter installieren möchten, können Sie diesen Befehlsblock verwenden:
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
    * Wählen Sie **7) Exit**. Folgen Sie den Anweisungen, um zum Terminal zurückzukehren.

7.  Erstellen Sie ein Override, damit der Diretta-Dienst bei Fehlern automatisch neu startet
    ```bash
    sudo mkdir -p /etc/systemd/system/diretta_alsa.service.d
    cat <<'EOT' | sudo tee /etc/systemd/system/diretta_alsa.service.d/restart.conf
    [Service]
    Restart=on-failure
    RestartSec=5
    EOT
    ```

8.  Starten Sie Diretta auf beiden Computern neu, damit die obigen Einstellungen wirksam werden. Auf dem Diretta Target:
    ```bash
    sudo systemctl restart diretta_alsa_target.service
    ```
    Danach auf dem Diretta Host:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl restart diretta_alsa.service
    ```

> ---
> ### ✅ Checkpoint: Kernsystem überprüfen
>
> Ihr Diretta-Kernsystem sollte nun voll funktionsfähig sein. Um alle Dienste und Verbindungen zu überprüfen, fahren Sie bitte mit [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) fort und führen Sie den universellen Befehl **System-Gesundheitscheck** sowohl auf dem Host als auch auf dem Target aus.
>
> ---

---

## 9. Optionale Roon-Integration

**Objective:** Wenn Sie ein Roon-Abonnent sind, ist dieser Abschnitt für Sie. Sie folgen diesen Schritten, um Roon Bridge zu installieren, Ihre neue Diretta-Zone zu aktivieren und Musik von Roon abzuspielen.

1.  Führen Sie `menu` auf dem Host aus, falls Sie nach dem vorherigen Schritt zum Terminal zurückgekehrt sind, andernfalls gehen Sie zum **Main menu**.

2.  **Roon Bridge installieren (auf dem Host):** Wenn Sie Roon verwenden, führen Sie die folgenden Schritte auf dem **Diretta-Host** aus:
    * Führen Sie `menu` aus.
    * Wählen Sie **INSTALL/UPDATE menu**.
    * Wählen Sie **INSTALL/UPDATE Roonbridge**.
    * Die Installation wird fortgesetzt und kann ein bis zwei Minuten dauern.

3.  **Roon Bridge aktivieren (auf dem Host):**
    * Wählen Sie **Audio menu** aus dem Hauptmenü.
    * Wählen Sie **SHOW audio service**.
    * Falls Sie **roonbridge** unter den aktivierten Diensten nicht sehen, wählen Sie **ROONBRIDGE enable/disable**.
    * Falls Sie [Anhang 6](#19-anhang-6-optionales-echtzeit-leistungstuning) bereits abgeschlossen haben, kann das Aktivieren von Roon Bridge den veralteten `rtapp`-Timer wieder einschalten. Kehren Sie zum Terminal zurück und schalten Sie ihn wieder aus:
      ```bash
      sudo systemctl disable --now rtapp.timer
      ```

4.  **Beide Geräte neu starten:** Für einen sauberen Start starten Sie sowohl das Target als auch den Host in dieser Reihenfolge neu:
    ```bash
    sudo sync && sudo reboot
    ```

5.  **Roon konfigurieren:**
    * Öffnen Sie Roon auf Ihrem Steuerungsgerät.
    * Gehen Sie zu `Settings` -> `Audio`.
    * Unter `diretta-host` sollten Sie Ihr Gerät sehen. Der Name basiert auf Ihrem DAC.
    * Klicken Sie auf `Enable`, geben Sie ihm einen Namen, und Sie können Musik abspielen!

Ihre dedizierte Diretta-Verbindung ist nun vollständig für eine makellose, isolierte Audiowiedergabe konfiguriert.
**Hinweis:** Die „Limited“-Zone für den Diretta-Target-Test verschwindet nach sechs Minuten Wiedergabe von hochauflösender Musik aus Roon. Dies ist normal. An diesem Punkt müssen Sie eine Lizenz für das Diretta-Target erwerben. Die Kosten betragen derzeit 100 € und die Aktivierung kann bis zu 48 Stunden dauern. Sie erhalten zwei E-Mails vom Diretta-Team. Die erste ist Ihre Quittung, die zweite Ihre Aktivierungsbenachrichtigung. Sobald Sie die Aktivierungs-E-Mail erhalten haben, starten Sie Ihren Target-Computer neu, damit die Aktivierung wirksam wird.

> ---
> ### ✅ Checkpoint: Roon-Integration überprüfen
>
> Wählen Sie Ihre neue Diretta-Zone in der Roon-Steuerungs-App aus und spielen Sie etwas Musik ab.
>
> Jetzt ist ein guter Zeitpunkt, zu [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) zurückzukehren und den universellen Befehl **System-Gesundheitscheck** sowohl auf dem Host als auch auf dem Target auszuführen, um die Konfiguration zu überprüfen.
>
> ---

---

## 10. Optionale UPnP-Integration

**Ziel:** Aktivieren Sie die UPnP/DLNA-Media-Renderer-Funktionen auf dem Diretta-Host mithilfe von MPD (Music Player Daemon) und UPMPDCLI, um die Kompatibilität mit vorgeschalteten Kontrollpunkten und Playern wie Audirvāna, JRiver Media Center, mconnect oder BubbleUPnP zu ermöglichen.

Diese Konfiguration ermöglicht es dem Diretta-Host, Standard-UPnP-Netzwerk-Streams zu empfangen und sie sauber in die synchronisierte Diretta-ALSA-Treiberschicht für die Übertragung über die Point-to-Point-Verbindung zum Target zu leiten.

> ---
> ### ⚠️ Topologie-Hinweis: Nur auf dem Host ausführen
>
> Alle in diesem Anhang beschriebenen Installations- und Konfigurationsschritte müssen ausschließlich auf dem **Diretta-Host** ausgeführt werden. Das Diretta-Target bleibt ein minimalistischer Protokoll-Endpunkt und erfordert keine Anpassungen für die UPnP-Wiedergabe.
>
> ---

### Schritt 1: MPD und UPMPDCLI installieren und aktivieren

1. Stellen Sie eine SSH-Verbindung her und melden Sie sich auf dem **Diretta-Host** an.
2. Starten Sie das AudioLinux-Konfigurationswerkzeug durch Ausführen von:
   ```bash
   menu
   ```
3. Navigieren Sie zum **INSTALL/UPDATE-Menü**.
4. Wählen Sie **INSTALL/UPDATE MPD** und lassen Sie das Installationsskript abschließen.
5. Kehren Sie zum Update-Bildschirm zurück, wählen Sie **INSTALL/UPDATE UPMPDCLI** und lassen Sie die Einrichtung abschließen.
6. Kehren Sie zum **Hauptmenü** zurück, wählen Sie das **Audio-Menü** und rufen Sie **SHOW audio service** auf.
7. Bestätigen Sie, dass sowohl **mpd** als auch **upmpdcli** aktiv sind. Wenn ein Dienst in der aktivierten Gruppe fehlt, wählen Sie **MPD enable/disable** bzw. **UPMPDCLI enable/disable**, um sie zu aktivieren.
8. Verlassen Sie das Menüsystem, um zur Terminal-Shell zurückzukehren.
9. Falls Sie [Anhang 6](#19-anhang-6-optionales-echtzeit-leistungstuning) bereits abgeschlossen haben, kann das Aktivieren dieser Dienste den veralteten `rtapp`-Timer wieder einschalten. Schalten Sie ihn wieder aus und starten Sie danach den Host neu, denn das Ausschalten des Timers macht bereits geänderte Prioritäten nicht rückgängig:
   ```bash
   sudo systemctl disable --now rtapp.timer
   sudo sync && sudo reboot
   ```

### Schritt 2: MPD-Audioausgabe konfigurieren

Um den decodierten Audiostream von MPD in die Diretta-Transportpipeline zu leiten, hängen Sie die benutzerdefinierten ALSA-Ausgabeparameter unten an die MPD-Konfigurationsdatei an:

```bash
if grep -q 'Custom Diretta ALSA Audio Output' /etc/mpd.conf; then
  echo "Diretta-ALSA-Audioausgabe bereits konfiguriert"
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

### Schritt 3: UPMPDCLI-Renderer und Netzwerkparameter konfigurieren

Aktualisieren Sie die UPMPDCLI-Konfigurationsparameter, um die korrekte Upstream-Netzwerkschnittstelle zu definieren und eine benutzerfreundliche Kennung für die Erkennung durch Ihre Steuerungsanwendungen zuzuweisen:

```bash
# 1. Die aktive LAN-Uplink-Schnittstelle dynamisch ermitteln (um einen einzelnen Schnittstellennamen zu garantieren)
UPNP_IFACE=$(ip route show default | awk '{print $5}' | head -n 1)

# 2. Vor dem Vornehmen von Änderungen überprüfen, ob eine Schnittstelle gefunden wurde
if [ -n "$UPNP_IFACE" ]; then
    echo "Aktive UPnP-Uplink-Schnittstelle gefunden: $UPNP_IFACE"
    if ! grep -q "# === Custom UPnP Network & Renderer Parameters ===" /etc/upmpdcli.conf; then
        echo "Benutzerdefinierte UPnP-Konfiguration wird angewendet..."
        cat <<EOT | sudo tee -a /etc/upmpdcli.conf

# === Custom UPnP Network & Renderer Parameters ===

# Für UPnP zu verwendende Netzwerkschnittstelle(n) (dynamisch ermittelt)
upnpiface = ${UPNP_IFACE}

# Media-Renderer-Parameter
# „Freundlicher Name“ für den Media-Renderer.
friendlyname = UpMpd-%h

# Spezifischer freundlicher Name für den UPnP/AV-Media-Renderer.
avfriendlyname = Diretta
EOT
    else
        echo "Konfiguration ist bereits in /etc/upmpdcli.conf vorhanden. Schnittstellenname wird aktualisiert, falls geändert..."
        sudo sed -i "s/^upnpiface[[:space:]]*=[[:space:]]*.*/upnpiface = ${UPNP_IFACE}/" /etc/upmpdcli.conf
    fi
else
    echo "FEHLER: Die Uplink-Schnittstelle konnte nicht programmgesteuert ermittelt werden." >&2
fi
```

### Schritt 4: Dienste neu starten

Führen Sie einen Systemd-Reload durch und starten Sie beide Hintergrund-Daemons neu, um das System zur Initialisierung Ihrer Konfigurations-Überschreibungen zu zwingen:

```bash
sudo systemctl daemon-reload
sudo systemctl restart mpd
sudo systemctl restart upmpdcli
```

> ---
> ### ✅ Kontrollpunkt: UPnP-Betrieb überprüfen
>
> Öffnen Sie die von Ihnen gewählte UPnP/DLNA-Steuerungsplattform auf einem mit dem Netzwerk verbundenen Remote-Gerät. Ihr System sollte den Endpunkt erkennen und **DIRETTA** als aktive, auswählbare Wiedergabezone anzeigen.
>
> Wenn Sie UPnP installiert und aktiviert haben, ist jetzt ein guter Zeitpunkt, zu [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) zurückzukehren und den universellen Befehl **System-Gesundheitscheck** sowohl auf dem Host als auch auf dem Target auszuführen.
>
> ---

---

## 11. Optionale NAA-Integration

**Objective:** Aktivieren Sie das Signalyst HQPlayer NAA (Network Audio Adapter)-Protokoll auf dem Diretta-Host.

---

## 12. Optionale LMS-Integration

**Objective:** Aktivieren Sie das SlimProto-Streaming-Protokoll zur Integration mit dem Lyrion Media Server auf dem Diretta-Host

Squeezelite ist ein kleiner Player, der sich mit Ihrem Lyrion Media Server (LMS) verbindet und die Musik über den Diretta-ALSA-Treiber an das Target ausgibt. Voraussetzung ist ein LMS-Server, der bereits an anderer Stelle in Ihrem Netzwerk läuft.

> ---
> ### ⚠️ Topologie-Hinweis: Nur auf dem Host ausführen
>
> Führen Sie alle Schritte in diesem Abschnitt auf dem **Diretta-Host** aus. Am Diretta-Target sind für die LMS-Wiedergabe keine Änderungen nötig.
>
> ---

### Schritt 1: Squeezelite installieren

1. Melden Sie sich per SSH auf dem **Diretta-Host** an und führen Sie Folgendes aus:
   ```bash
   menu
   ```
2. Wählen Sie **INSTALL/UPDATE menu**.
3. Wählen Sie **INSTALL/UPDATE Squeezelite**. Das kann einige Minuten dauern.
4. Verlassen Sie das Menüsystem, um zum Terminal zurückzukehren.

### Schritt 2: Squeezelite konfigurieren

1. Legen Sie die IP-Adresse Ihres LMS-Servers und den gewünschten Namen des Players fest. Passen Sie beide Werte an Ihr System an, bevor Sie diese Befehle ausführen:
   ```bash
   LMS_IP="192.168.1.50"
   PLAYER_NAME="Diretta"
   ```

2. Schreiben Sie in derselben Terminalsitzung die Konfigurationsdatei. Ihre Originaldatei wird als `/etc/squeezelite.conf.orig` gesichert:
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

Das bewirken die wichtigsten Einstellungen:

| Einstellung | Zweck |
| :--- | :--- |
| `-o hw:0,0` | Gibt direkt an die Diretta-Soundkarte aus. |
| `-a 100:32::0` | Verwendet Puffereinstellungen, die mit dem Diretta-Treiber funktionieren. Die Standardwerte von Squeezelite funktionieren nicht. |
| `-D :u32be` | Sendet DSD im nativen Format. Wenn Ihr DAC kein natives DSD unterstützt, verwenden Sie `CODEC=""`. |
| `-C 5` | Gibt die Soundkarte 5 Sekunden nach dem Ende der Wiedergabe frei. |

### Schritt 3: Squeezelite automatisch neu starten

Nach einem Neustart kann Squeezelite starten, bevor die Diretta-Soundkarte bereit ist. Es beendet sich dann und bleibt standardmäßig aus, bis es jemand von Hand startet. Mit dieser Datei versucht es das System alle 3 Sekunden erneut:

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

### Schritt 4: Squeezelite aktivieren und neu starten

1. Prüfen Sie, ob Squeezelite bereits aktiviert ist:
   ```bash
   systemctl is-enabled squeezelite
   ```
2. Wenn die Antwort nicht `enabled` lautet, führen Sie `menu` aus, wählen Sie **Audio menu** und dann **SQUEEZELITE enable/disable**. Dieser Eintrag schaltet zwischen Ein und Aus um, wählen Sie ihn also nur einmal. Kehren Sie danach zum Terminal zurück.
3. Falls Sie [Anhang 6](#19-anhang-6-optionales-echtzeit-leistungstuning) bereits abgeschlossen haben, kann das Aktivieren von Squeezelite den veralteten `rtapp`-Timer wieder einschalten. Schalten Sie ihn wieder aus:
   ```bash
   sudo systemctl disable --now rtapp.timer
   ```
4. Starten Sie den Host neu:
   ```bash
   sudo sync && sudo reboot
   ```

> ---
> ### ✅ Kontrollpunkt: LMS-Betrieb überprüfen
>
> Warten Sie nach dem Neustart etwa eine Minute und öffnen Sie dann LMS. Ihr Player sollte unter dem gewählten Namen in der Liste erscheinen. Wählen Sie ihn aus und spielen Sie Musik ab. Für eine bitgenaue Wiedergabe stellen Sie die Lautstärkeregelung des Players in LMS auf einen festen Ausgangspegel von 100 %.
>
> Wenn der Player nicht erscheint, prüfen Sie, ob Squeezelite läuft, und sehen Sie sich das Protokoll an:
> ```bash
> systemctl status squeezelite --no-pager
> tail -20 /var/log/squeezelite.log
> ```
>
> Jetzt ist ein guter Zeitpunkt, zu [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) zurückzukehren und den universellen Befehl **System-Gesundheitscheck** sowohl auf dem Host als auch auf dem Target auszuführen.
>
> ---

---

## 13. Optionale AES-Integration

**Objective:** Aktivieren Sie das AES67-Streaming-Protokoll mit niedriger Latenz für die Kompatibilität mit RAVENNA- und Dante-Audiodiensten auf dem Diretta-Host

---

## 14. Anhang 1: Optionale Lüftersteuerung für Argon ONE
Wenn Sie sich für ein Argon-ONE-Gehäuse für Ihren Raspberry Pi entschieden haben, geht das Standard-Installationsskript davon aus, dass Sie ein Debian-Betriebssystem verwenden. Da AudioLinux jedoch auf Arch Linux basiert, müssen Sie stattdessen diesen Schritten folgen.

Wenn Sie Argon-ONE-Gehäuse sowohl für den Diretta-Host als auch für das Target verwenden, müssen Sie diese Schritte auf beiden Computern ausführen.

### Schritt 1: Das `argon1.sh`-Skript aus dem Handbuch überspringen
Im Handbuch steht, dass Sie das Skript `argon1.sh` von download.argon40.com herunterladen und an `bash` übergeben sollen. Dies funktioniert unter AudioLinux nicht, da das Skript ein Debian-basiertes Betriebssystem voraussetzt. Überspringen Sie diesen Schritt und folgen Sie stattdessen den unten stehenden Schritten.

### Schritt 2: System konfigurieren:
Diese Befehle aktivieren die I2C-Schnittstelle und fügen das spezifische `dtoverlay` für das Argon-ONE-Gehäuse hinzu. Das Skript versucht zunächst, den Parameter `i2c_arm` zu entkommentieren, falls er auskommentiert ist, und fügt dann das `argonone`-Overlay hinzu, falls es fehlt. Dies verhindert Fehler und doppelte Einträge.
```bash
BOOT_CONFIG="/boot/config.txt"
I2C_PARAM="dtparam=i2c_arm=on"

# --- I2C aktivieren, indem die Zeile entkommentiert wird, falls sie existiert ---
if grep -q -F "#$I2C_PARAM" "$BOOT_CONFIG"; then
  echo "I2C-Parameter wird aktiviert..."
  sudo sed -i -e "s/^#\($I2C_PARAM\)/\1/" "$BOOT_CONFIG"
fi
```

### Schritt 3: `udev`-Berechtigungen konfigurieren
```bash
cat <<'EOT' | sudo tee /etc/udev/rules.d/99-i2c.rules
KERNEL=="i2c-[0-9]*", MODE="0666"
EOT
```

### Schritt 4: Das „Argon One“-Paket installieren
```bash
yay -S argonone-c-git
```

`yay` fragt, welche Pakete sauber neu gebaut werden sollen, welche Diffs angezeigt werden sollen und ob fortgefahren werden soll. Drücken Sie jedes Mal `Enter`, um die Vorgabe zu übernehmen.

**Hinweis:** Wenn der obige Befehl mit Kompilierungsfehlern fehlschlägt, können Sie dieses manuelle Verfahren ausprobieren, um das Paket zu reparieren und zu installieren:
```bash
# Das Paket-Repository klonen
git clone https://aur.archlinux.org/argonone-c-git.git
cd argonone-c-git

# Quellcode herunterladen, ohne zu bauen
makepkg -o

# Patch anwenden, um Compilerfehler mit GCC 14+ zu beheben
sed -i 's/_timer_thread()/_timer_thread(void *args)/g' src/argonone-c-git/src/event_timer.c

# Unter Verwendung der gepatchten Quelle kompilieren und installieren
makepkg -e -i --noconfirm

# Bereinigen
cd ..
rm -rf argonone-c-git
```

### Schritt 5: Argon-ONE-Gehäuse von Hardware- auf Softwaresteuerung umstellen
```bash
sudo pacman -S --noconfirm --needed i2c-tools libgpiod
```

```bash
# Systemd-Overrides erstellen, um das Gehäuse beim Booten in den Softwaremodus zu schalten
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

### Schritt 6: Den Dienst aktivieren
```bash
# Den systemd-Manager neu laden, um die neue Konfiguration zu lesen
sudo systemctl daemon-reload

# Den Dienst so aktivieren, dass er beim Booten startet
sudo systemctl enable argononed.service
```

### Schritt 7: Neustart
Starten Sie schließlich Ihren Raspberry Pi neu, damit alle Änderungen wirksam werden (zuerst das Target, dann der Host):
```bash
sudo sync && sudo reboot
```

Nun wird der Lüfter durch den Daemon gesteuert und der Einschaltknopf ist voll funktionsfähig.

### Schritt 8: Den Dienst überprüfen
```bash
systemctl status argononed.service
journalctl -u argononed.service -b
```

### Schritt 9: Lüftermodus und Einstellungen überprüfen:
Führen Sie den folgenden Befehl aus, um die aktuellen Konfigurationswerte anzuzeigen:
```bash
sudo argonone-cli --decode
```

Um diese Werte anzupassen, müssen Sie eine Konfigurationsdatei erstellen. Verwenden Sie diese Werte als Ausgangspunkt:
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

Restarten Sie den Dienst neu, um die neuen Konfigurationswerte zu übernehmen:
```bash
sudo systemctl restart argononed.service
echo ""
echo "Aktualisierte Lüfterwerte:"
sleep 5
sudo argonone-cli --decode
```

Jetzt können Sie die Werte nach Bedarf anpassen, indem Sie den obigen Schritten folgen.

---

## 15. Anhang 2: Optionale IR-Fernbedienung

Dieser Leitfaden enthält Anweisungen zur Installation und Konfiguration einer IR-Fernbedienung zur Steuerung von Roon. Die Einrichtung ist in zwei Teile unterteilt.

  * **Teil 1** behandelt die hardwarespezifische Einrichtung. Sie wählen **einen** der beiden Abschnitte, je nachdem, ob Sie den Flirc-USB-Empfänger oder den eingebauten Empfänger des Argon-One-Gehäuses verwenden.
  * **Teil 2** behandelt die Software-Einrichtung für das Steuerungsskript `roon-ir-remote`, die für beide Hardware-Optionen identisch ist.

**Hinweis:** Führen Sie diese Schritte _nur_ auf dem Diretta-Host aus .Das Target sollte nicht zur Weiterleitung von IR-Fernbedienungsbefehlen an den Roon Server verwendet werden.

---

### **Teil 1: Hardware-Einrichtung des IR-Empfängers**

*Folgen Sie dem Anhang für die von Ihnen verwendete Hardware.*

#### **Option 1: Einrichtung des Flirc USB-IR-Empfängers**

1.  **Das Flirc-Gerät erwerben und programmieren:**
    Sie benötigen den Flirc-USB-IR-Empfänger, der auf der Website erworben werden kann: [https://flirc.tv/products/flirc-usb-receiver](https://flirc.tv/products/flirc-usb-receiver)

    Das Flirc-Gerät muss auf einem Desktop-Computer mit der Flirc-GUI-Software programmiert werden.

      * Stecken Sie den Flirc in Ihren Desktop-Computer und öffnen Sie die Flirc-GUI.
      * Gehen Sie zu `Controllers` und wählen Sie `Full Keyboard`.
      * Programmieren Sie die für das Skript erforderlichen Tasten (z. B. KEY_UP, KEY_DOWN, KEY_ENTER etc.), indem Sie die Taste in der GUI anklicken und dann die entsprechende Taste auf Ihrer physischen Fernbedienung drücken.
      * Schließen Sie den Flirc nach der Programmierung an den **Diretta-Host** an.

2.  **Das Flirc-Gerät testen:**
    Überprüfen Sie, ob der Raspberry Pi den Flirc als Tastatur erkennt.

    ```bash
    sudo pacman -S --noconfirm evtest
    sudo evtest
    ```

    Wählen Sie das „Flirc“-Gerät aus dem Menü. Wenn Sie Tasten auf Ihrer Fernbedienung drücken, sollten Tastatur-Ereignisse auf dem Bildschirm ausgegeben werden.

3.  Springen Sie zu [Teil 2: Software-Einrichtung des Steuerungsskripts](#teil-2-software-einrichtung-des-steuerungsskripts)

---

#### **Option 2: Einrichtung der Argon-One-IR-Fernbedienung**

1.  **Die IR-Empfänger-Hardware aktivieren:**
    Sie müssen das Hardware-Overlay für den IR-Empfänger des Argon-One-Gehäuses aktivieren.

      * Dieser Befehl fügt das erforderliche Hardware-Overlay sicher zu Ihrer Datei `/boot/config.txt` hinzu und prüft vorher, ob es nicht bereits vorhanden ist.
        ```bash
        BOOT_CONFIG="/boot/config.txt"
        IR_CONFIG="dtoverlay=gpio-ir,gpio_pin=23"

        # IR-Fernbedienungs-Overlay hinzufügen, falls noch nicht vorhanden
        if ! sed 's/#.*//' $BOOT_CONFIG | grep -q -F "$IR_CONFIG"; then
          echo "Argon One IR-Empfänger wird aktiviert..."
          sudo sed -i "/# Uncomment this to enable infrared communication./a $IR_CONFIG" /boot/config.txt
        else
          echo "Argon One IR-Empfänger ist bereits aktiviert."
        fi
        ```
      * Ein Neustart ist erforderlich, damit die Hardware-Änderung wirksam wird.
        ```bash
        sudo sync && sudo reboot
        ```

2.  **IR-Tools installieren und Protokolle aktivieren:**
    Installieren Sie `ir-keytable`
    ```bash
    sudo pacman -S --noconfirm v4l-utils
    ```

3.  **Tasten-Scancodes erfassen:**
     Aktivieren Sie alle Kernel-Protokolle, damit Signale von Ihrer Fernbedienung decodiert werden können. Führen Sie das Test-Tool aus, um den eindeutigen Scancode für jede Fernbedienungstaste zu sehen.
    ```bash
    sudo ir-keytable -p all
    sudo ir-keytable -t
    ```

    Drücken Sie jede Taste, die Sie verwenden möchten, und notieren Sie sich den Scancode aus der Ausgabe des `MSC_SCAN`-Ereignisses (z. B. `value ca`). Drücken Sie `Ctrl+C`, wenn Sie fertig sind.

4.  **Die Keymap-Datei erstellen:**
    Diese Datei ordnet die Scancodes Standard-Tastennamen zu.

      * Erstellen Sie eine neue Keymap-Datei:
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
      * Wenn die Scancodes in der obigen Beispieldatei nicht mit den von Ihnen aufgezeichneten übereinstimmen, bearbeiten Sie die Datei (`sudo nano /etc/rc_keymaps/argon.toml`) und passen Sie sie entsprechend an.

5.  **Einen `systemd`-Dienst zum Laden der Keymap erstellen:**
    Dieser Dienst lädt Ihre Keymap beim Booten automatisch.

    Erstellen Sie eine neue Servicedatei und aktivieren Sie den Dienst:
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

6.  **Das Eingabegerät testen:**
    Überprüfen Sie, ob das System Tastatur-Ereignisse von der IR-Fernbedienung empfängt.

    ```bash
    sudo pacman -S --noconfirm evtest
    sudo evtest
    ```

    Wählen Sie das `gpio_ir_recv`-Gerät. Wenn Sie Tasten auf der Fernbedienung drücken, sollten die entsprechenden Tastenereignisse angezeigt werden.
    Drücken Sie `Ctrl+C`, wenn Sie den Test beendet haben.

---

### **Teil 2: Software-Einrichtung des Steuerungsskripts**

*Nachdem Sie Ihre Hardware in Teil 1 eingerichtet haben, folgen Sie diesen Schritten, um das Python-Steuerungsskript zu installieren und zu konfigurieren.*

### **Schritt 1: `audiolinux` zur Gruppe `input` hinzufügen**
Dies ist erforderlich, damit das `audiolinux`-Konto Zugriff auf Ereignisse des Fernbedienungsempfängers hat.
```bash
sudo usermod --append --groups input audiolinux
```
Melden Sie sich ab und wieder an, damit diese Änderung wirksam wird. Sie können dies mit folgendem Befehl überprüfen:
```bash
echo ""
echo ""
echo "Ihre Gruppenmitgliedschaften werden überprüft:"
echo "\$ groups"
groups
echo ""
echo "Oben sollten Sie sehen:"
echo "audiolinux realtime video input audio wheel"
```

---

### **Schritt 2: Python über `pyenv` installieren**

Installieren Sie `pyenv` und die neueste stabile Python-Version.

```bash
# Build-Abhängigkeiten installieren
sudo pacman -Syu --noconfirm
sudo pacman -S --noconfirm --needed base-devel git zlib bzip2 xz expat libffi openssl ncurses readline util-linux db gdbm sqlite vim jq

# Pyenv nur installieren, falls noch nicht installiert
if [ ! -d "$HOME/.pyenv" ]; then
  echo "--- pyenv wird installiert ---"
  curl -fsSL https://pyenv.run | bash
else
  echo "--- pyenv ist bereits installiert. Installation wird übersprungen. ---"
fi

# Shell für pyenv konfigurieren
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

# Die Datei einlesen (source), um pyenv in der aktuellen Shell verfügbar zu machen
. ~/.bashrc

# Die neueste Python-Version nur installieren und setzen, falls noch nicht installiert
PYVER=$(pyenv install --list | grep -E '^\s{2}3\.[0-9]+\.[0-9]+$' | tail -n 1 | tr -d ' ')

if ! pyenv versions --bare | grep -q "^${PYVER}$"; then
    # Gesamten Arbeitsspeicher in MB ermitteln
    TOTAL_MEM=$(awk '/^MemTotal:/ {print int($2/1024)}' /proc/meminfo)

    if [ "$TOTAL_MEM" -lt 1900 ]; then
        echo "--- Physischer RAM beträgt ${TOTAL_MEM}MB. Begrenzung auf 1 Kern, um ein Einfrieren zu verhindern. ---"
        export MAKE_OPTS="-j1"
        export MAKEFLAGS="-j1"
        mkdir -p "$HOME/pyenv_build_scratch"
        export TMPDIR="$HOME/pyenv_build_scratch"
    else
        echo "--- Physischer RAM beträgt ${TOTAL_MEM}MB. Paralleler Build wird fortgesetzt. ---"
    fi

    echo "--- Python ${PYVER} wird installiert. Dies wird einige Minuten dauern... ---"
    pyenv install "$PYVER"
    [ -n "$TMPDIR" ] && [ -d "$TMPDIR" ] && rm -rf "$TMPDIR"
else
    echo "--- Python ${PYVER} ist bereits installiert. ---"
fi

pyenv global "$PYVER"
```

**Hinweis:** Es ist normal, dass der Teil `Installing Python-3.15.2...` etwa 10 Minuten dauert, da Python aus den Quellen kompiliert wird. Geben Sie nicht auf! Entspannen Sie sich bei schöner Musik über Ihr neues Diretta-System, während Sie warten. Es sollte verfügbar sein, während Python auf dem Host installiert wird.

---

### **Schritt 3: Das `roon-ir-remote`-Software-Repository herunterladen**

Klonen Sie das Skript-Repository oder aktualisieren Sie es, falls Sie bereits eine Kopie haben.

```bash
cd
# Das Repository klonen, falls noch nicht vorhanden, andernfalls aktualisieren
if [ ! -d "roon-ir-remote" ]; then
  git clone https://github.com/dsnyder0pc/roon-ir-remote.git
else
  (cd roon-ir-remote && git pull)
fi
```

---

### **Schritt 4: Die Roon-Umgebungskonfigurationsdatei erstellen**

Konfigurieren Sie das Skript mit Ihren Roon-Details. **Hinweis:** Die `event_mapping`-Codes müssen mit den in Ihrem Hardware-Setup definierten Tastennamen übereinstimmen (`KEY_ENTER`, `KEY_VOLUMEUP` etc.).

```bash
bash <<'EOF'
# --- Skript-Anfang ---

# Roon-Zone abrufen und in einer Variablen speichern
echo "Geben Sie den Namen Ihrer Roon-Zone ein."
echo "WICHTIG: Dies muss genau mit dem Zonennamen in der Roon-App übereinstimmen (Groß-/Kleinschreibung beachten)."
# Diese Zeile ist der Fix: < /dev/tty weist read an, das Terminal zu verwenden
read -rp "Geben Sie den Namen Ihrer Roon-Zone ein: " MY_ROON_ZONE < /dev/tty

# Erkennen, ob Flirc-/Tastatur-Mapping erforderlich ist
if [ -f "/etc/systemd/system/ir-keymap.service" ]; then
    VOL_UP_CODE="KEY_VOLUMEUP"
    VOL_DOWN_CODE="KEY_VOLUMEDOWN"
    echo "--- Standard-IR-Empfänger erkannt. KEY_VOLUMEUP/DOWN wird verwendet. ---"
else
    VOL_UP_CODE="KEY_UP"
    VOL_DOWN_CODE="KEY_DOWN"
    echo "--- Flirc/HID-Adapter erkannt. KEY_UP/DOWN wird für die Lautstärke verwendet. ---"
fi

# Sicherstellen, dass das Zielverzeichnis existiert
mkdir -p roon-ir-remote

# Die Konfigurationsdatei mittels Here-Dokument erstellen
# Die Variable wird nun korrekt ersetzt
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
echo "✅ Konfigurationsdatei 'roon-ir-remote/app_info.json' wurde erfolgreich erstellt."

# --- Skript-Ende ---
EOF
```

---

### **Schritt 5: `roon-ir-remote` vorbereiten und testen**

Installieren Sie die Abhängigkeiten des Skripts in einer virtuellen Umgebung und führen Sie es zum ersten Mal aus.

```bash
cd ~/roon-ir-remote
# Die virtuelle Umgebung nur erstellen, falls sie noch nicht existiert
if ! pyenv versions --bare | grep -q "^roon-ir-remote$"; then
  echo "--- Virtuelle Umgebung 'roon-ir-remote' wird erstellt ---"
  pyenv virtualenv roon-ir-remote
else
  echo "--- Virtuelle Umgebung 'roon-ir-remote' existiert bereits ---"
fi
pyenv activate roon-ir-remote
pip3 install --upgrade pip
pip3 install -r requirements.txt

python roon_remote.py
```

Beim ersten Start des Skripts müssen Sie **die Erweiterung in Roon autorisieren**, indem Sie zu `Settings` -> `Extensions` gehen.

Während Musik in Ihrer neuen Diretta-Roon-Zone abgespielt wird, richten Sie Ihre IR-Fernbedienung direkt auf den Diretta-Host-Computer und drücken Sie die Wiedergabe-/Pause-Taste (möglicherweise die mittlere Taste auf dem Steuerkreuz). Versuchen Sie auch „Weiter“ und „Zurück“. Falls dies nicht funktioniert, überprüfen Sie Ihr Terminalfenster auf Fehlermeldungen. Wenn Sie den Test beendet haben, geben Sie `Ctrl+C` ein, um das Programm zu beenden.

---

### **Schritt 6: Einen `systemd`-Dienst erstellen**

Erstellen Sie einen Dienst, um das Skript automatisch im Hintergrund auszuführen. Er ist an Roon Bridge gebunden, sodass die Fernbedienung zusammen mit ihm startet, stoppt und neu startet und auf einem Host ohne installierte Roon Bridge vollständig übersprungen wird.

```bash
cat <<EOT | sudo tee /etc/systemd/system/roon-ir-remote.service
[Unit]
Description=Roon IR Remote Service
After=network-online.target roonbridge.service
Wants=network-online.target
# Roon Bridge muss installiert sein und laufen: Die Fernbedienung steuert eine Roon-Zone.
# Wird sauber übersprungen, wenn es fehlt, und gestoppt, sobald Roon Bridge stoppt.
ConditionPathExists=/opt/RoonBridge/VERSION
PartOf=roonbridge.service

[Service]
Type=simple
User=${LOGNAME}
Group=${LOGNAME}
WorkingDirectory=/home/${LOGNAME}/roon-ir-remote
# Überspringt den Start (ohne Fehler), wenn Roon Bridge installiert ist, aber nicht läuft.
ExecCondition=/usr/bin/systemctl is-active --quiet roonbridge.service
# Überspringt den Start (ohne Fehler), wenn kein Flirc- oder Argon-IR-Empfänger erkannt wird.
ExecCondition=/usr/bin/grep -qE "flirc Keyboard|gpio_ir_recv" /proc/bus/input/devices
ExecStart=/home/${LOGNAME}/.pyenv/versions/roon-ir-remote/bin/python /home/${LOGNAME}/roon-ir-remote/roon_remote.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOT

# Startet die Fernbedienung erneut, sobald Roon Bridge hochfährt. PartOf= überträgt nur
# Stopps und Neustarts, und ein Wants= auf eine fehlende Unit ist harmlos, daher ist dieses
# Drop-in auch auf einem Host sicher, auf dem Roon Bridge noch nicht installiert ist.
sudo mkdir -p /etc/systemd/system/roonbridge.service.d
cat <<EOT | sudo tee /etc/systemd/system/roonbridge.service.d/10-roon-ir-remote.conf
[Unit]
Wants=roon-ir-remote.service
EOT

# Den Dienst aktivieren und starten
sudo systemctl daemon-reload
sudo systemctl enable --now roon-ir-remote.service

# Den Status überprüfen
sudo systemctl status roon-ir-remote.service
```

---

### **Schritt 7: Die Protokolle kurz beobachten:**
```bash
journalctl -b -u roon-ir-remote.service -f
```

Drücken Sie `Ctrl+C`, sobald Sie sich vergewissert haben, dass alles wie erwartet funktioniert.

---

### **Schritt 8: Das Skript `set-roon-zone` installieren**
Es ist praktisch, ein Skript zu haben, mit dem Sie den Namen der Roon-Zone später bei Bedarf aktualisieren können. So installieren Sie es:
```bash
curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/set-roon-zone
sudo install -m 0755 set-roon-zone /usr/local/bin/
rm set-roon-zone
```

Um es zu nutzen, melden Sie sich einfach auf dem Diretta-Host-Computer an und geben Sie ein:
```bash
set-roon-zone
```
Folgen Sie den Anweisungen, um den neuen Namen für Ihre Roon-Zone einzugeben. Möglicherweise müssen Sie das Root-Passwort eingeben, damit die Änderungen wirksam werden.

**Hinweis: Ein besserer Weg, die Zone einzustellen**
Obwohl dieses Skript einwandfrei funktioniert, ist die empfohlene Methode zur Änderung der Roon-Zone die Verwendung der Webanwendung AnCaolas Link System Control, die in [Anhang 4](#17-anhang-4-optionale-web-oberfläche-zur-systemsteuerung) beschrieben wird. Die Weboberfläche bietet eine eigene Seite zum Anzeigen und Bearbeiten des Zonennamens von Ihrem Smartphone oder Browser aus.

### **Schritt 9: Fertig! 📈**

> ---
> ### ✅ Checkpoint: Überprüfen Sie Ihr IR-Fernbedienungs-Setup
>
> Ihre IR-Fernbedienungs-Hardware und -Software sollten nun konfiguriert sein. Um das Setup zu überprüfen, fahren Sie mit [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) fort und führen Sie den universellen Befehl **System-Gesundheitscheck** auf dem Diretta-Host aus.
>
> ---

Ihre IR-Fernbedienung sollte nun Roon steuern. Viel Spaß!

---

## 16. Anhang 3: Optionaler Purist-Modus
Auf dem Diretta-Target-Computer gibt es nur minimale Netzwerk- und Hintergrundaktivitäten, die nicht mit der Musikwiedergabe über das Diretta-Protokoll zusammenhängen. Einige Benutzer bevorzugen jedoch zusätzliche Maßnahmen, um die Wahrscheinlichkeit solcher Aktivitäten weiter zu verringern. Wir befinden uns bereits an der äußersten Grenze der Audioleistung, also warum nicht?

---
> KRITISCHE WARNUNG: NUR für das Diretta-Target
>
> Das `purist-mode`-Skript und alle Anweisungen in diesem Anhang sind ausschließlich für das Diretta-Target gedacht.
>
> Installieren oder führen Sie dieses Skript NICHT auf dem Diretta-Host aus. Andernfalls wird die Verbindung des Hosts zu Ihrem Hauptnetzwerk getrennt, wodurch er unerreichbar wird und nicht mehr mit Ihrem Roon Core oder Streaming-Diensten kommunizieren kann. Dies würde das gesamte System funktionsunfähig machen, bis Sie Konsolenzugriff (mit einer physischen Tastatur und einem Monitor) erlangen, um die Änderungen rückgängig zu machen.
---

### Schritt 1: Das `purist-mode`-Skript installieren **(nur auf dem Diretta-Target-Computer)**
```bash
# Falls der Purist Mode bereits installiert und aktiv ist, ausschalten, damit der Download funktioniert
[ -x /usr/local/bin/purist-mode ] && purist-mode --revert

curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/purist-mode
sudo install -m 0755 purist-mode /usr/local/bin
rm purist-mode

# Skript zur Anzeige des Purist-Modus-Status beim Login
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

Um es auszuführen, melden Sie sich einfach auf dem Diretta-Target an und geben Sie `purist-mode` ein:
```bash
purist-mode
```

Zum Beispiel:
```text
[audiolinux@diretta-target ~]$ purist-mode
This script requires sudo privileges. You may be prompted for a password.
🚀 Activating Purist Mode...
  -> Stopping time synchronization service (chronyd)...
  -> Disabling DNS lookups...
  -> Overriding gateway with high-priority blackhole route...

✅ Purist Mode is ACTIVE.
```

Hören Sie eine Weile hinein, um festzustellen, ob Ihnen der Klang (oder das beruhigende Gefühl) besser gefällt.

---

### Schritt 2: Den Purist-Modus standardmäßig aktivieren

Wenn Sie sich entschieden haben, den Klang mit aktiviertem Purist-Modus zu bevorzugen, machen Sie diesen zur Standardeinstellung nach jedem Neustart.

```bash
echo ""
echo "- Purist-Modus wird deaktiviert, um einen sauberen Zustand zu gewährleisten"
purist-mode --revert

echo ""
echo "- Dienst zur Rückkehr in den Standardmodus bei jedem Systemstart wird erstellt"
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
echo "- Dienst für die verzögerte automatische Aktivierung wird erstellt"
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
echo "- Neue Dienste werden aktiviert"
sudo systemctl daemon-reload
sudo systemctl enable purist-mode-revert-on-boot.service
sudo systemctl enable purist-mode-auto.service
```

**Hinweis:** Wenn Sie mit den weiteren Anhängen fortfahren möchten, schließen Sie zuerst Schritt 3 unten ab und führen Sie dann `purist-mode-auto-disable` auf dem Target aus. Der Purist Mode schaltet DNS ab, sodass spätere Downloads auf dem Target fehlschlagen würden. Schalten Sie ihn mit `purist-mode-auto-enable` wieder ein, wenn Sie fertig sind.

---

### Schritt 3: Einen Wrapper um den Befehl `menu` installieren
Viele Funktionen in AudioLinux erfordern einen Internetzugang. Damit alles wie erwartet funktioniert, fügen wir einen Wrapper um den Befehl `menu` hinzu, der den Purist-Modus deaktiviert, während Sie das Menü verwenden, und ihn beim Verlassen des Menüs wieder aktiviert.

```bash
if grep -q menu_wrapper ~/.bashrc; then
  :
else
  echo ""
  echo "Wrapper um den menu-Befehl hinzufügen"
  cat <<'EOT' | tee -a ~/.bashrc

# Benutzerdefinierter Wrapper für das AudioLinux-Menü zur Verwaltung des Purist-Modus
menu_wrapper() {
  local was_active=false
  # Den anfänglichen Status des Purist-Modus überprüfen, indem nach der Backup-Datei gesucht wird.
  if [ -f "/etc/nsswitch.conf.purist-bak" ]; then
    was_active=true
  fi

  # Wenn der Purist-Modus aktiv war, wird er für das Menü vorübergehend deaktiviert.
  if [ "$was_active" = true ]; then
    echo "Berechtigungen zur Verwaltung des Purist-Modus werden überprüft..."
    sudo -v

    echo "Purist-Modus wird vorübergehend deaktiviert, um das Menü auszuführen..."
    purist-mode --revert > /dev/null 2>&1 # Leise zurücksetzen
  fi

  # Den originalen menu-Befehl aufrufen
  /usr/bin/menu

  # Wenn der Purist-Modus zuvor aktiv war, wird er jetzt wieder aktiviert.
  if [ "$was_active" = true ]; then
    echo "Purist-Modus wird reaktiviert..."
    purist-mode > /dev/null 2>&1 # Leise aktivieren
    echo "Purist-Modus ist wieder aktiv."
  fi
}

# Den 'menu'-Befehl als Alias auf unsere neue Wrapper-Funktion legen
alias menu='menu_wrapper'
# Aliase zur Verwaltung des automatischen Purist-Modus-Dienstes
alias purist-mode-auto-enable='echo "Purist-Modus wird beim Systemstart aktiviert..."; purist-mode; sudo systemctl enable purist-mode-auto.service'
alias purist-mode-auto-disable='echo "Purist-Modus wird beim Systemstart deaktiviert..."; purist-mode --revert; sudo systemctl disable --now purist-mode-auto.service'
EOT
fi

source ~/.bashrc
```

---

### Die Zustände des Purist-Modus verstehen

Das Purist-Modus-System ist flexibel gestaltet, sodass Sie es manuell steuern oder nach dem Systemstart automatisch aktivieren lassen können. Es arbeitet in zwei Hauptzuständen:

  * **Deaktiviert (Standard-Modus):**
    Dies ist der normale, voll funktionsfähige Zustand des Diretta-Targets. Das Netzwerk-Gateway ist aktiv, alle Dienste (`chronyd`, `argononed`) laufen und das Gerät arbeitet ohne Einschränkungen.

  * **Aktiviert (Purist-Modus):**
    Dies ist der optimierte Zustand für anspruchsvolles Hören. Das Netzwerk-Gateway wird getrennt, um Internetverkehr zu verhindern, und nicht benötigte Hintergrunddienste (einschließlich des Argon-ONE-Lüfters) werden gestoppt, um alle potenziellen Systemstörungen zu minimieren.

Diese Zustände werden auf zwei Arten verwaltet: **automatisch** beim Booten und **manuell** über die Befehlszeile.

#### Automatische Steuerung (Beim Booten)

Der Boot-Vorgang ist sicher und vorhersehbar gestaltet, mit einer optionalen automatischen Umschaltung in den Purist-Modus.

1.  **Zwingendes Zurücksetzen beim Booten:** Unabhängig von dem Zustand, in dem es heruntergefahren wurde, bootet das Diretta-Target **immer** zuerst im **Standard-Modus**. Dies ist eine wichtige Funktion, die sicherstellt, dass essenzielle Dienste wie die Netzwerkzeitsynchronisation korrekt ausgeführt werden können.

2.  **Optionale Auto-Aktivierung:** Wenn Sie die automatische Funktion aktiviert haben, wartet das System nach dem Booten bis zu 60 Sekunden und schaltet dann automatisch in den **Purist-Modus**. Dies bietet ein komfortables Benutzererlebnis für diejenigen, die immer im optimierten Zustand hören möchten.

#### Manuelle Steuerung (Interaktive Nutzung)

Sie haben jederzeit die volle interaktive Kontrolle über das System.

  * Um den Purist-Modus für eine Hörsitzung **manuell zu aktivieren**, melden Sie sich auf dem Diretta-Target-Computer an und führen Sie aus:

    ```bash
    purist-mode
    ```

  * Um den Purist-Modus **manuell zu deaktivieren** und zum Standardbetrieb zurückzukehren, führen Sie aus:

    ```bash
    purist-mode --revert
    ```

  * Um das **automatische Boot-Verhalten** zu steuern, verwenden Sie die praktischen Aliase auf dem Diretta-Target:

    ```bash
    # Dies aktiviert die automatische Aktivierung nach dem Stellen der Uhr beim nächsten Booten
    purist-mode-auto-enable

    # Dies deaktiviert die automatische Aktivierung beim nächsten Booten
    purist-mode-auto-disable
    ```

---

## 17. Anhang 4: Optionale Web-Oberfläche zur Systemsteuerung

Dieser Anhang enthält Anweisungen zur Installation einer einfachen webbasierten Anwendung auf dem Diretta-Host. Diese Anwendung bietet eine benutzerfreundliche Oberfläche, auf die über ein Smartphone oder Tablet zugegriffen werden kann, um wichtige Funktionen Ihres Diretta-Systems zu verwalten, einschließlich des Purist-Modus auf dem Target und der Einstellungen für die Roon-IR-Fernbedienung auf dem Host.

> **KRITISCHE WARNUNG: Führen Sie diese Schritte sorgfältig aus.**
> Dieses Setup beinhaltet das Erstellen eines neuen Benutzers und das Ändern von Sicherheitseinstellungen. Befolgen Sie die Anweisungen genau, um sicherzustellen, dass das System sicher und funktionsfähig bleibt.

Das Setup ist in zwei Teile unterteilt: Zuerst konfigurieren wir das **Diretta-Target** so, dass es Befehle sicher akzeptiert, und zweitens installieren wir die Webanwendung auf dem **Diretta-Host**. Seien Sie jedoch aufmerksam, da wir häufig zwischen den Hosts wechseln.

---

### **Teil 1: Diretta-Target-Konfiguration**

Auf dem **Diretta-Target** erstellen wir einen neuen Benutzer mit sehr eingeschränkten Berechtigungen. Diesem Benutzer wird es nur gestattet, die spezifischen Befehle auszuführen, die zur Verwaltung des Purist-Modus erforderlich sind.

1.  **SSH-Verbindung zum Diretta-Target:**
    ```bash
    ssh diretta-target
    ```

2.  **Einen neuen Benutzer für die App erstellen:**
    Dieser Befehl erstellt einen neuen Benutzer namens `purist-app` und dessen Heimatverzeichnis. Eine gültige Shell ist erforderlich, damit nicht-interaktive SSH-Befehle funktionieren.
    ```bash
    sudo useradd --create-home --shell /bin/bash purist-app
    ```

3.  **Sichere Befehlsskripte erstellen:**
    Wir werden eine Reihe kleiner, dedizierter Skripte erstellen. Dies sind die *einzigen* Aktionen, die die Web-App ausführen darf. Dies ist ein wichtiger Sicherheitsschritt.
    ```bash
    # Skript zum Abrufen des aktuellen Status, einschließlich des Lizenzstatus
    cat <<'EOT' | sudo tee /usr/local/bin/pm-get-status
    #!/bin/bash
    IS_ACTIVE="false"
    IS_AUTO_ENABLED="false"
    LICENSE_LIMITED="false"

    # Auf Purist-Modus prüfen
    if [ -f "/etc/nsswitch.conf.purist-bak" ]; then
      IS_ACTIVE="true"
    fi

    # Prüfen, ob der Autostart aktiviert ist
    if systemctl is-enabled --quiet purist-mode-auto.service; then
      IS_AUTO_ENABLED="true"
    fi

    # Den validierten Boot-Cache auf einen aktiven Evaluierungs-Link prüfen
    if [ ! -f /run/diretta/license.cache ] || grep -q "http" /run/diretta/license.cache; then
      LICENSE_LIMITED="true"
    fi

    # Unsere MTU melden, damit der Host eine Verbindung erkennt, deren beide Enden nicht übereinstimmen
    MTU=$(cat /sys/class/net/end0/mtu 2>/dev/null || echo 0)

    # Und Direttas eigene MTU, die darüber entscheidet, ob die Nutzlast eines
    # Zyklus in einen einzigen Frame passt. Schritt 2 schreibt beide zusammen,
    # daher stimmen sie normalerweise überein, doch danach erzwingt das nichts,
    # und driften sie auseinander, meldete der Host einen halb so langen Zyklus.
    ETHER_MTU=$(awk -F= '/^EtherMTU=/ {print $2}' /opt/diretta-alsa-target/diretta_app_target_setting.inf 2>/dev/null)
    [ -n "$ETHER_MTU" ] || ETHER_MTU=0

    # Alle Status-Flags als ein einzelnes JSON-Objekt ausgeben
    echo "{\"purist_mode_active\": $IS_ACTIVE, \"auto_start_enabled\": $IS_AUTO_ENABLED, \"license_needs_activation\": $LICENSE_LIMITED, \"mtu\": $MTU, \"ether_mtu\": $ETHER_MTU}"
    EOT

    # Skript zum Umschalten des Purist-Modus
    cat <<'EOT' | sudo tee /usr/local/bin/pm-toggle-mode
    #!/bin/bash
    if [[ "$1" == "--enforce" ]]; then
        # Absolute Erzwingung: Wenn es aktiv sein soll, führen Sie das
        # Baseline-Skript erneut aus, um wiederbelebte Standardrouten zu bereinigen.
        if [ -f "/etc/nsswitch.conf.purist-bak" ]; then
            /usr/local/bin/purist-mode
        fi
    elif [ -f "/etc/nsswitch.conf.purist-bak" ]; then
        /usr/local/bin/purist-mode --revert
    else
        /usr/local/bin/purist-mode
    fi
    EOT

    # Skript zum Umschalten des Autostart-Dienstes
    cat <<'EOT' | sudo tee /usr/local/bin/pm-toggle-auto
    #!/bin/bash
    if systemctl is-enabled --quiet purist-mode-auto.service; then
      systemctl disable --now purist-mode-auto.service
    else
      systemctl enable purist-mode-auto.service
    fi
    EOT

    # Das Skript zum Neustart des Diretta-Dienstes erstellen
    cat <<'EOT' | sudo tee /usr/local/bin/pm-restart-target
    #!/bin/bash
    # Startet den Diretta-ALSA-Target-Dienst neu.
    # Dieses Skript soll über sudo durch den purist-app-Benutzer aufgerufen werden.
    /usr/bin/systemctl restart diretta_alsa_target.service
    EOT

    # Das Skript zum Abrufen der Diretta-Lizenz-URL erstellen
    cat <<'EOT' | sudo tee /usr/local/bin/pm-get-license-url
    #!/bin/bash

    # Die einzige Aufgabe dieses Skripts ist es, die beim Booten erstellte Cache-Datei zu lesen.
    readonly CACHE_FILE="/run/diretta/license.cache"

    if [ -s "$CACHE_FILE" ]; then
        # Wenn der Cache existiert und Inhalt hat, diesen anzeigen.
        cat "$CACHE_FILE"
    else
        # Wenn nicht, einen hilfreichen Fehler nach stderr ausgeben und beenden.
        echo "Fehler: Lizenz-Cache nicht gefunden oder leer." >&2
        exit 1
    fi
    EOT

    # Skript zum Einstellen der Verbindungsgeschwindigkeit erstellen
    cat <<'EOT' | sudo tee /usr/local/bin/pm-set-link
    #!/bin/bash
    # Profilskript zur Durchsetzung physischer Verbindungsgrenzen des Targets
    # Refaktoriert unter Verwendung expliziter Advertisement-Masken, um Hardware-Deadlocks zu verhindern

    SPEED="$1"

    if [ "$SPEED" = "10" ]; then
        echo "10-Mbit/s-Begrenzung (Super Purist) wird eingeplant..."
        /usr/bin/sh -c "sleep 1 && sudo /usr/bin/ethtool -s end0 advertise 0x002" >/dev/null 2>&1 < /dev/null &
    elif [ "$SPEED" = "100" ]; then
        echo "100-Mbit/s-Begrenzung (Purist) wird eingeplant..."
        /usr/bin/sh -c "sleep 1 && sudo /usr/bin/ethtool -s end0 advertise 0x008" >/dev/null 2>&1 < /dev/null &
    elif [ "$SPEED" = "1000" ]; then
        echo "Begrenzungen werden aufgehoben. Volles 10/100/1000-Portfolio wird wiederhergestellt (Standard)..."
        /usr/bin/sh -c "sleep 1 && sudo /usr/bin/ethtool -s end0 advertise 0x03f" >/dev/null 2>&1 < /dev/null &
    else
        echo "Verwendung: $0 [10|100|1000]"
        exit 1
    fi
    EOT

    # Skript zum Neustarten oder Ausschalten dieser Maschine erstellen
    cat <<'EOT' | sudo tee /usr/local/bin/pm-power
    #!/bin/bash
    # Startet diese Maschine im Auftrag der Web-UI neu oder schaltet sie aus.
    # Der Befehl wird abgekoppelt, sodass der Aufrufer sofort zurückkehrt: auf dem Target
    # schließt die SSH-Sitzung sauber, und auf dem Host erhält der Browser seine
    # Bestätigung, bevor die Maschine heruntergefahren wird.

    case "$1" in
        reboot)   ACTION="reboot" ;;
        poweroff) ACTION="poweroff" ;;
        *) echo "Usage: $0 [reboot|poweroff]" >&2; exit 1 ;;
    esac

    echo "Scheduling ${ACTION}..."
    /usr/bin/sh -c "sleep 2 && /usr/bin/systemctl ${ACTION}" >/dev/null 2>&1 < /dev/null &
    EOT

    # Die neuen Skripte ausführbar machen
    sudo chmod -v +x /usr/local/bin/pm-*
    ```

4.  **Sudo-Berechtigungen erteilen:**
    Dieser Schritt ermöglicht es dem Benutzer `purist-app`, diese Skripte mit Root-Rechten und ohne die Notwendigkeit eines interaktiven Terminals auszuführen.
    ```bash
    cat <<'EOT' | sudo tee /etc/sudoers.d/purist-app
    # Sudo anweisen, kein TTY für den Benutzer purist-app zu erfordern
    Defaults:purist-app !requiretty

    # Dem Benutzer purist-app erlauben, die spezifischen Steuerungsskripte ohne Passwort auszuführen
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-get-status
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-toggle-mode
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-toggle-auto
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-restart-target
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-get-license-url
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-set-link
    purist-app ALL=(ALL) NOPASSWD: /usr/local/bin/pm-power
    EOT
    ```

5.  **Die Diretta-Lizenz-Cache-Datei beim Booten befüllen**
    Das Abrufen der Diretta-Lizenz-URL erfordert eine Internetverbindung. Wenn der Purist-Modus standardmäßig aktiviert ist, kann das Target die URL niemals abrufen. Beim Booten ist der Purist-Modus jedoch für bis zu 60 Sekunden deaktiviert, um die Uhrzeit einzustellen und nach einer Diretta-Lizenzaktivierung zu suchen. Wir können dieses Zeitfenster nutzen, um auch die URL abzurufen.
    ```bash
    # Das Skript herunterladen, die korrekten Berechtigungen setzen und im Systempfad platzieren
    curl -LO https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/create-diretta-cache.sh
    sudo install -m 0755 create-diretta-cache.sh /usr/local/bin/
    rm create-diretta-cache.sh

    # Einen Dienst zum Befüllen des Lizenzstatus-Caches erstellen
    cat <<'EOT' | sudo tee /etc/systemd/system/diretta-cache.service
    [Unit]
    Description=Asynchronous Diretta License Cache Collector
    After=network.target purist-mode-revert-on-boot.service
    Before=purist-mode-auto.service

    [Service]
    Type=oneshot
    RemainAfterExit=yes
    # systemd erstellt /run/diretta und behält es über Unit-Neustarts hinweg bei
    RuntimeDirectory=diretta
    RuntimeDirectoryMode=0755
    RuntimeDirectoryPreserve=yes
    # Blockieren Sie die Ausführung sauber hier, bis der Host auf ein Ping antwortet
    TimeoutStartSec=infinity
    ExecStartPre=/bin/bash -c "until ping -c 1 -q 172.20.0.1 &>/dev/null; do sleep 2; done"
    ExecStart=/usr/local/bin/create-diretta-cache.sh
    Restart=no

    [Install]
    WantedBy=multi-user.target
    EOT

    # Systemd neu laden, um die aktualisierte Drop-in-Konfiguration zu übernehmen
    sudo rm -rf /etc/systemd/system/purist-mode-revert-on-boot.service.d
    sudo systemctl daemon-reload
    sudo systemctl enable diretta-cache.service

    # Führen Sie das Skript einmal manuell aus
    sudo /usr/local/bin/create-diretta-cache.sh
    ls -l /run/diretta/license.cache
    ```

---

### **Teil 2: Diretta-Host-Konfiguration**

Nun führen wir auf dem **Diretta-Host** alle Schritte zur Installation und Konfiguration der Webanwendung durch. Sie sollten für diesen gesamten Abschnitt als Benutzer `audiolinux` eingeloggt sein.

1.  **SSH-Verbindung zum Diretta-Host:**
    ```bash
    ssh diretta-host
    ```

2.  **Einen dedizierten SSH-Schlüssel generieren:**
    Dies erstellt ein neues SSH-Schlüsselpaar speziell für die Web-App. Es wird keine Passphrase vergeben.
    ```bash
    [ -f ~/.ssh/purist_app_key ] || ssh-keygen -t ed25519 -f ~/.ssh/purist_app_key -N "" -C "purist-app-key"
    ```

3.  **SSH konfigurieren und den Schlüssel auf das Target kopieren:**
    Dieser Schritt erstellt eine SSH-Konfiguration und kopiert den öffentlichen Schlüssel sicher auf das Target.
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

    # Den öffentlichen Schlüssel in das Heimatverzeichnis des Targets kopieren
    echo "--> Öffentlicher Schlüssel wird auf das Target kopiert..."
    scp -o StrictHostKeyChecking=accept-new ~/.ssh/purist_app_key.pub diretta-target:
    ```

4.  **Den Schlüssel auf dem Target autorisieren:**
    ```bash
    ssh diretta-target

    ```

    Sobald Sie auf dem Target eingeloggt sind, führen Sie dieses Skript aus, um den Schlüssel für den Benutzer 'purist-app' einzurichten
    ```bash
    echo "--> Setup-Skript wird auf dem Target ausgeführt..."
    if [ -s purist_app_key.pub ]; then
    # Den öffentlichen Schlüssel aus der soeben kopierten Datei lesen
    PUB_KEY=$(cat purist_app_key.pub)

    # Sicherstellen, dass das .ssh-Verzeichnis existiert und die korrekten Berechtigungen hat
    sudo mkdir -p /home/purist-app/.ssh
    sudo chmod 0700 /home/purist-app/.ssh

    # Die Datei authorized_keys mit den erforderlichen Sicherheitsbeschränkungen erstellen
    echo "command=\"sudo \$SSH_ORIGINAL_COMMAND\",from=\"172.20.0.1\",no-port-forwarding,no-x11-forwarding,no-agent-forwarding,no-pty ${PUB_KEY}" | sudo tee /home/purist-app/.ssh/authorized_keys > /dev/null

    # Endgültige Besitzer und Berechtigungen setzen
    sudo chown -R purist-app:purist-app /home/purist-app/.ssh
    sudo chmod 0600 /home/purist-app/.ssh/authorized_keys

    # Die kopierte öffentliche Schlüsseldatei bereinigen
    rm purist_app_key.pub

    echo "✅ SSH-Schlüssel wurde erfolgreich auf dem Target autorisiert."
    else
      echo "purist_app_key.pub nicht gefunden. Wiederholen Sie zuerst den vorherigen Schritt auf dem Host."
    fi
    ```

5.  **Die Remote-Befehle manuell testen (Empfohlen):**
    Bevor Sie die Web-App starten, testen Sie die schreibgeschützten Remote-Befehle vom Terminal des **Diretta-Hosts** aus, um zu bestätigen, dass das Backend funktioniert.
    ```bash
    # Den Status-Befehl testen (sollte eine JSON-Zeichenkette zurückgeben)
    ssh -i ~/.ssh/purist_app_key purist-app@diretta-target '/usr/local/bin/pm-get-status'

    # Den Befehl zum Abrufen des Lizenzstatus testen.
    ssh -i ~/.ssh/purist_app_key purist-app@diretta-target '/usr/local/bin/pm-get-license-url'
    ```

6.  **Python über pyenv** auf dem **Diretta-Host** installieren (Sie können diesen Schritt überspringen, wenn Sie dies bereits für die IR-Fernbedienung getan haben)
    Installieren Sie `pyenv` und die neueste stabile Python-Version.
    ```bash
    # Build-Abhängigkeiten installieren
    sudo pacman -Syu --noconfirm
    sudo pacman -S --noconfirm --needed base-devel git zlib bzip2 xz expat libffi openssl ncurses readline util-linux db gdbm sqlite vim jq

    # Pyenv nur installieren, falls noch nicht installiert
    if [ ! -d "$HOME/.pyenv" ]; then
      echo "--- pyenv wird installiert ---"
      curl -fsSL https://pyenv.run | bash
    else
      echo "--- pyenv ist bereits installiert. Installation wird übersprungen. ---"
    fi

    # Shell für pyenv konfigurieren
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

    # Die Datei einlesen (source), um pyenv in der aktuellen Shell verfügbar zu machen
    . ~/.bashrc

    # Die neueste Python-Version nur installieren und setzen, falls noch nicht installiert
    PYVER=$(pyenv install --list | grep -E '^\s{2}3\.[0-9]+\.[0-9]+$' | tail -n 1 | tr -d ' ')
    if ! pyenv versions --bare | grep -q "^${PYVER}$"; then
      # Gesamten Arbeitsspeicher in MB ermitteln
      TOTAL_MEM=$(awk '/^MemTotal:/ {print int($2/1024)}' /proc/meminfo)

      if [ "$TOTAL_MEM" -lt 1900 ]; then
        echo "--- Physischer RAM beträgt ${TOTAL_MEM}MB. Begrenzung auf 1 Kern, um ein Einfrieren zu verhindern. ---"
        export MAKE_OPTS="-j1"
        export MAKEFLAGS="-j1"
        mkdir -p "$HOME/pyenv_build_scratch"
        export TMPDIR="$HOME/pyenv_build_scratch"
      else
        echo "--- Physischer RAM beträgt ${TOTAL_MEM}MB. Paralleler Build wird fortgesetzt. ---"
      fi

      echo "--- Python ${PYVER} wird installiert. Dies wird einige Minuten dauern... ---"
      pyenv install $PYVER
      [ -n "$TMPDIR" ] && [ -d "$TMPDIR" ] && rm -rf "$TMPDIR"
    else
      echo "--- Python ${PYVER} ist bereits installiert. ---"
    fi

    pyenv global $PYVER
    ```

    **Hinweis:** Es ist normal, dass der Teil `Installing Python-3.15.2...` etwa 10 Minuten dauert, da Python aus den Quellen kompiliert wird. Geben Sie nicht auf! Entspannen Sie sich bei schöner Musik über Ihre neue Diretta-Zone in Roon, während Sie warten. Diese sollte verfügbar sein, während Python auf dem Host installiert wird.

7.  **Avahi und Python-Abhängigkeiten auf dem Diretta-Host installieren:**

    **Hinweis:** OPTIONAL – Wenn Sie mehr als einen Diretta-Host in Ihrem Netzwerk haben, stellen Sie bitte sicher, dass diese eindeutige Namen besitzen. Sie können einen Befehl wie den folgenden verwenden, um diesen umzubenennen, bevor Sie fortfahren:

    ```bash
    # Optional den Diretta-Host umbenennen, falls dies Ihr zweiter Aufbau im selben Netzwerk ist
    sudo hostnamectl set-hostname diretta-host2
    ```

    Dieser Schritt wird auf dem **Diretta-Host** ausgeführt. Er installiert den Avahi-Daemon und verwendet eine `requirements.txt`-Datei, um Flask in einer dedizierten virtuellen Umgebung zu installieren.
    ```bash
    # Avahi für die .local-Namensauflösung installieren
    sudo pacman -Syu --noconfirm
    sudo pacman -S --noconfirm avahi

    # Den Namen der USB-Ethernet-Schnittstelle dynamisch ermitteln (z. B. enp... oder enu1...)
    USB_INTERFACE=$(ip -o link show | awk -F': ' '/en[pu]/{print $2}')

    # Ein Konfigurations-Override für Avahi erstellen, um es auf die USB-Schnittstelle zu isolieren
    echo "--- Avahi wird für die Verwendung der Schnittstelle konfiguriert: $USB_INTERFACE ---"
    sudo mkdir -p /etc/avahi/avahi-daemon.conf.d
    cat <<EOT | sudo tee /etc/avahi/avahi-daemon.conf.d/interface-scoping.conf
    [server]
    allow-interfaces=$USB_INTERFACE
    deny-interfaces=end0
    EOT

    # Avahi veröffentlicht den einzigen Namen, auf den die Web-UI antwortet, also bei einem Absturz neu starten
    sudo mkdir -p /etc/systemd/system/avahi-daemon.service.d
    cat <<EOT | sudo tee /etc/systemd/system/avahi-daemon.service.d/restart.conf
    [Unit]
    StartLimitIntervalSec=0

    [Service]
    Restart=always
    RestartSec=2
    EOT
    sudo systemctl daemon-reload

    # Den Avahi-Daemon aktivieren und starten
    sudo systemctl enable --now avahi-daemon.service

    # Das Anwendungsverzeichnis und die Requirements-Datei erstellen
    mkdir -p ~/purist-mode-webui
    echo "Flask" > ~/purist-mode-webui/requirements.txt

    # Eine virtuelle Umgebung erstellen und Abhängigkeiten installieren
    echo "--- Python-Umgebung für das Web-UI wird eingerichtet ---"
    # Die virtuelle Umgebung nur erstellen, falls sie noch nicht existiert
    if ! pyenv versions --bare | grep -q "^purist-webui$"; then
      echo "--- Virtuelle Umgebung 'purist-webui' wird erstellt ---"
      pyenv virtualenv purist-webui
    else
      echo "--- Virtuelle Umgebung 'purist-webui' existiert bereits ---"
    fi
    pyenv activate purist-webui
    pip install -r ~/purist-mode-webui/requirements.txt
    pyenv deactivate
    ```

8.  **Die Flask-App installieren:**
    Laden Sie das Python-Skript direkt von GitHub in das Anwendungsverzeichnis auf dem **Diretta-Host** herunter.
    ```bash
    curl -L https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/purist-mode-webui.py -o ~/purist-mode-webui/app.py
    ```

9. **Port-Binding-Berechtigung erteilen**
    Wir müssen der Python-Ausführungsdatei die Berechtigung erteilen, sich an Port 80 des Diretta-Hosts zu binden, damit unsere Web-App starten kann.
    ```bash
    # Das Paket installieren, welches den Befehl 'setcap' bereitstellt
    sudo pacman -S --noconfirm --needed libcap

    # Den realen Pfad zur Python-Ausführungsdatei ermitteln, unter Auflösung aller symbolischen Links
    PYTHON_EXEC=$(readlink -f /home/audiolinux/.pyenv/versions/purist-webui/bin/python)

    # Die Port-Binding-Berechtigung direkt der endgültigen Python-Ausführungsdatei erteilen
    echo "Capability wird auf die reale Datei angewendet: ${PYTHON_EXEC}"
    sudo setcap 'cap_net_bind_service=+ep' "$PYTHON_EXEC"
    ```

10. **Das Power-Skript installieren und Sudo-Berechtigungen auf dem Host erteilen:**
    Der Host benötigt dasselbe `pm-power`-Skript wie das Target, damit die Web-UI beide Hälften des Gespanns herunterfahren kann. Erstellen Sie es also auch hier:
    ```bash
    cat <<'EOT' | sudo tee /usr/local/bin/pm-power
    #!/bin/bash
    # Startet diese Maschine im Auftrag der Web-UI neu oder schaltet sie aus.
    # Der Befehl wird abgekoppelt, sodass der Aufrufer sofort zurückkehrt: auf dem Target
    # schließt die SSH-Sitzung sauber, und auf dem Host erhält der Browser seine
    # Bestätigung, bevor die Maschine heruntergefahren wird.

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

    Erteilen Sie anschließend die Sudo-Berechtigungen. Dieser Schritt ist entscheidend, damit die Webanwendung die erforderlichen Roon-Dienste neu starten und den Host ohne Passwort neu starten oder ausschalten kann.
    ```bash
    cat <<'EOT' | sudo tee /etc/sudoers.d/webui-restarts
    # Dem Web-UI (das als audiolinux läuft) erlauben, Host-Profile durchzusetzen und Dienste neu zu starten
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

11. **Die Flask-App interaktiv testen:**
    Führen Sie nun die App über die Befehlszeile auf dem **Diretta-Host** aus, um sicherzustellen, dass sie korrekt startet.
    ```bash
    cd ~/purist-mode-webui
    pyenv activate purist-webui
    python app.py
    ```
    Sie sollten eine Ausgabe sehen, die anzeigt, dass der Flask-Server auf Port **8080** gestartet wurde. Rufen Sie von einem anderen Gerät aus [http://diretta-host.local:8080](http://diretta-host.local:8080) auf. Wenn es funktioniert, kehren Sie zum SSH-Terminal zurück und drücken Sie `Ctrl+C`, um den Server zu stoppen.

12. **Den `systemd`-Dienst erstellen:**
    Dieser Dienst führt die Web-App automatisch auf dem **Diretta-Host** aus, wobei die korrekte Python-Ausführungsdatei aus unserer virtuellen `pyenv`-Umgebung verwendet wird.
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

13. **Die Web-App aktivieren und starten:**
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl stop purist-webui.service
    sudo systemctl enable --now purist-webui.service
    ```

14. **Die Protokolle kurz beobachten:**
    ```bash
    journalctl -b -u purist-webui.service -f
    ```

15. **Das Web-UI mit der endgültigen URL testen:**
    Öffnen Sie einen Browser unter [http://diretta-host.local](http://diretta-host.local) und beobachten Sie die Protokolle auf Fehler.

Drücken Sie `Ctrl+C`, sobald Sie sich vergewissert haben, dass alles wie erwartet funktioniert.

---

### **Zugriff auf das Web-UI**

Sie sind startklar! Öffnen Sie einen Webbrowser auf Ihrem Smartphone, Tablet oder Computer, der mit demselben Netzwerk wie der Diretta-Host verbunden ist. Navigieren Sie zur Hauptseite:

[http://diretta-host.local](http://diretta-host.local)

---
> **Ein Hinweis zu Sicherheitswarnungen des Browsers**
> Wenn Sie http://diretta-host.local zum ersten Mal besuchen, zeigt Ihr Browser wahrscheinlich eine Sicherheitswarnung an, dass die Verbindung nicht sicher sei. Dies ist zu erwarten und kann sicher umgangen werden. Die Warnung erscheint, weil die Verbindung Standard-`HTTP` anstelle von verschlüsseltem `HTTPS` verwendet – eine bewusste Entscheidung, um den Verarbeitungsaufwand auf dem Audiogerät zu minimieren. Da die App nur in Ihrem privaten Heimnetzwerk läuft und keine sensiblen Daten verarbeitet, können Sie getrost auf „Weiter zur Website“ klicken.
---

Auf der Startseite führt Sie eine Navigationsleiste am oberen Rand zu den verschiedenen Bedienfeldern:

* **Home:** Die Hauptstartseite mit Links zu den verschiedenen Anwendungen. Sie enthält außerdem das Bedienfeld **Point-to-Point Link**, das die ausgehandelte Verbindungsgeschwindigkeit und die MTU anzeigt, die derzeit in `setting.inf` gesetzten Perioden `CycleTime` und `InfoCycle` sowie die höchsten DSD- und PCM-Formate, die diese Werte zulassen. Während der Wiedergabe misst es zusätzlich die Verbindung selbst und zeigt unter jedem konfigurierten Wert, was es vorfindet: den Zyklus, auf dem der Host tatsächlich sendet, das Intervall, in dem das Target tatsächlich meldet, die mittlere Framegröße und den genutzten Anteil der Leitung. Ein gemessener Wert trägt in seinen ersten Sekunden ein `~`, solange er noch eine Näherung und kein Befund ist. Wenn Sie in einem Desktop-Browser über eine Zelle fahren, wird erklärt, was der Wert bedeutet. Die Formatangaben leiten sich aus der in [**Anhang 9**](#22-anhang-9-optionale-jumbo-frames-optimierung) beschriebenen Regel einer Übertragung pro Zyklus ab, verschieben sich also, während Sie die Jumbo-Frames-Stufen durchlaufen, und die beiden Zyklusperioden ändern sich erneut zwischen Purist- und Super-Purist-Modus. Zwei MTU-Fehler werden rot hervorgehoben, sobald das Bedienfeld den Beleg dafür hat: wenn Host und Target sich über die Schnittstellen-MTU uneinig sind — der stille Ausfall, bei dem die Verbindung steht, aber jeder Frame voller Größe verworfen wird — und wenn die `EtherMTU` des Targets von seiner eigenen Schnittstelle abweicht, wodurch Diretta kleiner sendet, als sämtliche Werte darüber annehmen. Beides erfordert einen Besuch der Registerkarte **Purist-Modus-App**, denn keine andere Seite fragt das Target überhaupt etwas; bis dahin nimmt das Bedienfeld an, dass beide Enden übereinstimmen — was sie tun, sofern Sie nicht eines davon allein geändert haben. Solange das Diretta-Target nicht lizenziert ist, trägt die Seite außerdem eine Karte **License Activation Required** (Lizenzaktivierung erforderlich) mit dem eigenen Kauf-Link dieses Targets und einer Schaltfläche **Restart Services** (Dienste neu starten), die nach abgeschlossenem Kauf zu drücken ist; die Karte verschwindet, sobald das Target sich als lizenziert meldet. Solange sie zu sehen ist, wird alles, was oberhalb der 48-kHz-Grenze der Testphase abgespielt wird — also jede native DSD-Rate —, unter den Formatwerten gelb dargestellt, denn das Target bricht die Wiedergabe nach sechs Minuten ab.

* **Power-Button:** Der rote Power-Button oben rechts auf jeder Seite bietet **Reboot System** und **Power Off System**. Beide wirken auf das Gerätepaar und fahren zuerst das Target und wenige Sekunden später den Host herunter, da das Target nur über den Host erreichbar ist. Vor jeder Aktion wird eine Bestätigung verlangt. Nach dem Ausschalten müssen beide Geräte von Hand wieder eingeschaltet werden.

* **Purist-Modus-App:** Diese Seite enthält die Steuerelemente zum Umschalten des Purist-Modus und seines Autostart-Verhaltens auf dem Diretta-Target. Sie aktualisiert sich alle 30 Sekunden automatisch, um den aktuellen Status anzuzeigen.

* **IR-Fernbedienung-App:** Dieser Link erscheint nur, wenn Sie die Einrichtung der IR-Fernbedienung abgeschlossen haben (Anhang 2) *und* Roon Bridge auf dem Host installiert ist, da die Fernbedienung eine Roon-Zone steuert. Wenn Sie Roon Bridge später hinzufügen, erscheint der Reiter von selbst. Diese Seite bietet ein einfaches Formular zum Anzeigen und Aktualisieren des Namens der Roon-Zone, die Ihre Fernbedienung steuern soll. Diese Seite aktualisiert sich nicht automatisch, sodass Sie sich so viel Zeit nehmen können, wie Sie für Ihre Änderungen benötigen.

### 🔗 Hinweis zur vollen Funktionalität des Web-UI

Die Stufe **Super Purist** erscheint erst dann in der Web-Oberfläche, wenn Sie die Hardware- und Dienstkonfigurationen in [**Anhang 8: Optionale Purist-Netzwerkgeschwindigkeiten**](#21-anhang-8-optionale-puristische-netzwerkgeschwindigkeiten) abgeschlossen haben. Die Oberfläche benötigt die dort eingerichteten Skripte, Flags und `limit-speed-100m.service`, um die physische Verbindungsgeschwindigkeit zu ändern und zu halten; bis dahin bietet die Purist-Mode-Seite nur Standard und Purist an.

> ---
> ### ✅ Checkpoint: Überprüfen Sie Ihr Web-UI-Setup
>
> Das Purist-Modus-Web-UI sollte nun betriebsbereit sein. Um alle Komponenten dieser komplexen Funktion zu überprüfen, fahren Sie mit [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) fort und führen Sie den universellen Befehl **System-Gesundheitscheck** sowohl auf dem Host als auch auf dem Target aus.
>
> ---

## 18. Anhang 5: System-Gesundheitschecks

Nach dem Ausfüllen wichtiger Abschnitte dieser Anleitung ist es ratsam, einen schnellen Qualitätssicherungs-Check (QA) durchzuführen, um zu überprüfen, ob alles korrekt konfiguriert ist.

Wir haben ein intelligentes Skript erstellt, das automatisch erkennt, ob Sie es auf dem **Diretta-Host** oder dem **Diretta-Target** ausführen, und die entsprechenden Überprüfungen vornimmt.

### **So führen Sie den Check aus**

Führen Sie auf dem Host oder dem Target den folgenden einzelnen Befehl aus. Er lädt das QA-Skript herunter und führt es aus, was einen detaillierten Bericht über den Status Ihres Systems liefert. Wenn Sie gerade neu gestartet haben, warten Sie zuerst etwa eine Minute, da einige Dienste verzögert starten.

```bash
curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/main/scripts/qa.sh | sudo bash
```

---

## 19. Anhang 6: Optionales Echtzeit-Leistungstuning

Die folgenden Schritte sind optional, werden aber Benutzern empfohlen, die das absolute Maximum an Leistung aus ihrem Diretta-Setup herausholen möchten. Die Strategie basiert auf Ratschlägen des AudioLinux-Autors Piero und zielt darauf ab, sowohl auf dem Host- als auch auf dem Target-Gerät eine möglichst stabile und elektrisch rauscharme Umgebung zu schaffen.

Dies wird erreicht, indem **CPU-Isolierung** genutzt wird, um bestimmte Prozessorkerne ausschließlich Audioaufgaben zuzuweisen und sie so vom restlichen Betriebssystem abzuschirmen, sowie durch die präzise Abstimmung von **Echtzeitprioritäten** (Realtime priorities), damit der Audiodatenpfad niemals unterbrochen wird.

> **Hinweis:** Dies ist ein fortgeschrittener Tuning-Prozess. Bitte stellen Sie sicher, dass Ihr Diretta-Kernsystem voll funktionsfähig ist, indem Sie die Abschnitte 1–9 der Hauptanleitung abschließen, bevor Sie fortfahren. Eine angemessene Kühlung für beide Raspberry Pi-Geräte ist unerlässlich.

---

### **Teil 1: Optimierung des Diretta-Targets**

Das Ziel für das Target ist es, es in einen reinen Audio-Endpunkt mit geringer Latenz zu verwandeln. Wir werden die Diretta-Anwendung auf einem einzelnen, dedizierten CPU-Kern isolieren und ihr eine hohe, aber nicht übermäßige Echtzeitpriorität zuweisen.

#### **Schritt 6.1: Einen CPU-Kern für die Audioanwendung isolieren**

Dieser Schritt reserviert einen CPU-Kern exklusiv für die Diretta-Target-Anwendung.

1.  SSH-Verbindung zum Diretta-Target:
    ```bash
    ssh diretta-target
    ```
2.  Rufen Sie das AudioLinux-Menüsystem auf:
    ```bash
    menu
    ```
3.  Navigieren Sie zum Menü **ISOLATED CPU CORES configuration** (unter **SYSTEM menu**).

4.  Bestätigen Sie, dass isolated cores deaktiviert ist. Wenn nicht, verwenden Sie Option 3, um es zu deaktivieren:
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

5.  Navigieren Sie zurück zum Menü **ISOLATED CPU CORES configuration** (unter **SYSTEM menu**). Folgen Sie den Eingabeaufforderungen genau wie unten gezeigt, um die **Kerne 2 und 3** zu isolieren und die Diretta-Anwendung diesen zuzuweisen.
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

6.  Nachdem der Vorgang abgeschlossen ist, kehren Sie zum Terminal zurück.

> **Ein Hinweis zur automatischen IRQ-Affinität:** Sie werden vielleicht bemerken, dass das Skript meldet, es habe auch die `end0`-Netzwerk-IRQs auf demselben Kern isoliert. Dies ist kein Fehler, sondern eine intelligente Optimierung. Das Skript heftet (pinnt) die Netzwerk-Interrupts automatisch an denselben Kern wie die Anwendung, die das Netzwerk nutzt, wodurch ein möglichst effizienter Datenpfad entsteht.

#### **Schritt 6.2: Den veralteten `rtapp`-Timer deaktivieren**
```bash
sudo systemctl stop rtapp.timer
sudo systemctl disable rtapp.timer
```

#### **Schritt 6.3: Neustart, um die Änderungen zu übernehmen.**
```bash
sudo sync && sudo reboot
```

---

### **Teil 2: Optimierung des Diretta-Hosts**

Das Ziel für den Host ist es, den Diretta-Dienst-Threads dedizierte Verarbeitungsressourcen bereitzustellen, jedoch ohne hohe Echtzeitprioritäten zu verwenden. CPU-Isolierung ist hier ein mächtigeres Werkzeug, da sie verhindert, dass die Prozesse überhaupt unterbrochen werden.

#### **Schritt 6.4: CPU-Kerne für Audioanwendungen isolieren**

Dieser Schritt reserviert zwei CPU-Kerne für die Verarbeitung der Diretta-Host-Dienst-Threads.

1.  SSH-Verbindung zum Diretta-Host:
    ```bash
    ssh diretta-host
    ```
2.  Rufen Sie das AudioLinux-Menüsystem auf:
    ```bash
    menu
    ```
3.  Navigieren Sie zum Menü **ISOLATED CPU CORES configuration** (unter **SYSTEM menu**).

4.  Bestätigen Sie, dass isolated cores deaktiviert ist. Wenn nicht, verwenden Sie Option 3, um es zu deaktivieren:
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

5.  Navigieren Sie zurück zum Menü **ISOLATED CPU CORES configuration** (unter **SYSTEM menu**). Folgen Sie den Aufforderungen, um die **Kerne 2 und 3** zu isolieren und sie Diretta ALSA zuzuweisen.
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

6.  Nachdem der Vorgang abgeschlossen ist, kehren Sie zum Terminal zurück.

---

#### **Schritt 6.5: Den veralteten `rtapp`-Timer deaktivieren**
```bash
sudo systemctl stop rtapp.timer
sudo systemctl disable rtapp.timer
```

> **Warnung:** Prüfen Sie dies erneut, sobald Sie einen Audiodienst aktivieren. Das Aktivieren eines beliebigen Dienstes über das AudioLinux-Menü, etwa Roon Bridge, MPD, UPMPDCLI oder Squeezelite, kann diesen Timer wieder einschalten. Der Timer kann die Audio-Threads von Diretta über die Priorität des Netzwerkanschlusses anheben, und wir vermuten, dass dies den Host während der Wiedergabe einfrieren kann: Die Musik stoppt und neue SSH-Anmeldungen bleiben hängen. Führen Sie zur Prüfung `systemctl is-enabled rtapp.timer` aus. Lautet die Antwort nicht `disabled`, wiederholen Sie die beiden obigen Befehle und starten Sie danach den Host neu. Das Ausschalten des Timers macht bereits geänderte Prioritäten nicht rückgängig.

#### **Schritt 6.6: Neustart, um die Änderungen zu übernehmen.**
```bash
sudo sync && sudo reboot
```

## 20. Anhang 7: Optionale IRQ- und Thread-Optimierungen

### Teil 1: USB-Pfad-Isolierung auf dem Diretta-Target
Standardmäßig können USB-Interrupts selbst bei isolierten CPU-Kernen immer noch mit den Ressourcen auf den „unruhigen“ Systemkernen (0 und 1) konkurrieren. Dieses Skript identifiziert dynamisch den spezifischen USB-Controller, an den Ihr DAC angeschlossen ist, und heftet (pinnt) dessen Hardware-Interrupts an Ihre isolierten Audiokerne (2 und 3). Beim Raspberry Pi 5 werden die USB-Controller vom RP1-Chip verwaltet, wodurch wir Hardware-Interrupts an bestimmte Kerne leiten können.

**Hinweis:** Beim Raspberry Pi 4 hängen alle USB-Anschlüsse an einem einzigen Controller, dessen Interrupt sich nicht von Kern 0 verschieben lässt. Das Skript erkennt dies und heftet stattdessen den Kernel-Thread, der die eigentliche USB-Arbeit erledigt, an die Kerne 2 und 3; anschließend installiert es einen kleinen Dienst, der dies bei jedem Start wiederholt. Nur ein kurzes Wecksignal verbleibt auf Kern 0. Das Skript hinterlegt die Einstellungen für beide Boards, egal auf welchem Sie es ausführen; eine auf dem einen Board vorbereitete Karte oder ein Image funktioniert daher auch im anderen. Die Einstellungen für das nicht vorhandene Board bewirken nichts.

1.  Stellen Sie sicher, dass Ihr DAC eingeschaltet und mit dem Target verbunden ist.
2.  Starten Sie die Musikwiedergabe auf dem Diretta-Target. Dies stellt sicher, dass das Skript aktiven Interrupt-Verkehr erkennen kann; ein Raspberry Pi 4 benötigt dies nicht. Wenn Sie nichts zur Hand haben, können Sie diesen Befehl auf dem Host ausführen:
    ```bash
    aplay /usr/share/sounds/alsa/Noise.wav
    ```
3.  Führen den folgenden Befehl auf dem Diretta-Target aus:
    ```bash
    curl -fsSL https://raw.githubusercontent.com/dsnyder0pc/rpi-for-roon/refs/heads/main/scripts/usb-isolation.sh | sudo bash
    ```
4.  Starten Sie das System neu, um die Änderungen zu übernehmen:
    ```bash
    sudo sync && sudo reboot
    ```

**Was dies bewirkt:** Das Skript lokalisiert den aktiven DAC-Pfad (z. B. xhci-hcd:usb1 oder xhci-hcd:usb3). Es pinnt diesen Pfad sofort und fügt anschließend beide USB-2.0-Anschlüsse zu Ihrer AudioLinux-Isolierungsgruppe hinzu, um einen zu 100 % isolierten Datenpfad vom Netzwerkeingang bis zum USB-Ausgang zu erstellen. Sie können den DAC später an den anderen USB-2.0-Anschluss anschließen, ohne das Skript erneut auszuführen. Auf einem Raspberry Pi 4 heftet es stattdessen den xHCI-IRQ-Thread (`irq/<n>-xhci_hcd`) an die Kerne 2 und 3 und aktiviert `usb-irq-thread-isolation.service`, um dies beim Start zu wiederholen.

---

### Teil 2: Thread-Optimierung auf dem Diretta-Host

Mit den Echtzeit-Kernel-Optimierungen kann der Diretta-Host nun ein aggressiveres Paketintervall verarbeiten, was zu einer verbesserten Klangqualität führen kann. Dieser letzte Schritt reduziert den Parameter `CycleTime` von 800 auf 514 Mikrosekunden. Dieser kleinere Zeitabstand zwischen den Paketen stellt sicher, dass alle Inhalte bis zu DSD256 und DXD (32-Bit, 352.8 kHz) nur ein Paket pro Zyklus erfordern. Wir können Diretta-Threads auch bestimmten Kernen zuweisen.

1.  Melden Sie sich per SSH auf dem **Diretta-Host** an, falls Sie nicht bereits eingeloggt sind.
2.  Führen Sie den folgenden Befehl aus, um die optimierte Einstellung anzuwenden:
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
3.  Starten Sie den Diretta-Dienst neu, damit die Änderung wirksam wird:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl restart diretta_alsa.service
    ```

> ---
> ### ✅ Checkpoint: Echtzeit-Tuning überprüfen
>
> Ihr erweitertes Echtzeit-Tuning sollte nun abgeschlossen sein. Um alle Komponenten dieser neuen Konfiguration zu überprüfen, kehren Sie bitte zu [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) zurück und führen Sie den universellen Befehl **System-Gesundheitscheck** sowohl auf dem Host als auch auf dem Target aus.
>
> ---

## 21. Anhang 8: Optionale puristische Netzwerkgeschwindigkeiten

**Ziel:** Reduzierung des elektrischen Rauschens und Verbesserung der Präzision des Betriebssystem-Schedulers durch Begrenzung der dedizierten Netzwerkverbindungsgeschwindigkeit und explizites Deaktivieren von Energy Efficient Ethernet (EEE).

Obwohl es kontraintuitiv erscheint, kann die Reduzierung der Verbindungsgeschwindigkeit von 1 Gbit/s auf 100 Mbit/s (oder sogar 10 Mbit/s) auf der dedizierten Verbindung (`end0`) die Klangqualität verbessern. Die niedrigere Betriebsfrequenz von 100BASE-TX (31,25 MHz gegenüber 62,5 MHz) erzeugt weniger Rauschen (RFI). Im Extremfall senkt eine Reduzierung auf 10 Mbit/s die Frequenz auf nur noch 10 MHz. Darüber hinaus verhindert die Deaktivierung von EEE, dass die Verbindung in den Ruhezustand wechselt, was Latenzspitzen (Flapping) eliminiert und eine absolut stabile Verbindung auf der Raspberry Pi 5-Hardware gewährleistet.

> ---
> ### 🎧 Deep Dive: Warum ein Limit auf 10 Mbit/s klangliche „Ruhe“ bringt
>
> Die Beschränkung Ihrer dedizierten Audioverbindung auf 10 Mbit/s bringt strikte Formatbeschränkungen mit sich – die Wiedergabe wird auf maximal **natives DSD64** und **32-Bit/96 kHz PCM** begrenzt. Für Hörer, die der Redbook-CD-Qualität oder standardmäßigen High-Res-Dateien den Vorzug geben, bringt dieser Kompromiss jedoch erhebliche klangliche Vorteile, da die eigentlichen Ursachen digitaler Schärfe angegangen werden.
>
> * **Drastisch niedrigere Trägerfrequenzen:** Standard-Gigabit-Ethernet arbeitet mit einem Hochfrequenz-Trägersignal von 62,5 MHz (unter Verwendung einer komplexen Multi-Level-Codierung). Die Reduzierung auf 100 Mbit/s senkt diese auf 31,25 MHz. Der Schritt hinunter zu einer 10-Mbit/s-Verbindung (10BASE-T) nutzt ein wunderbar einfaches Manchester-Codierungsverfahren, das mit einer nativen Trägerfrequenz von nur **10 MHz** arbeitet. Diese enorme Reduzierung der Betriebsfrequenz verringert die im Gehäuse und entlang des Kabels entstehenden Hochfrequenzstörungen (RFI) erheblich.
> * **Reduzierter Verarbeitungsaufwand auf dem Target:** Netzwerke mit hoher Bandbreite zwingen die Netzwerkkarte (NIC) und die CPU dazu, Datenpakete in einem schnellen, aggressiven Rhythmus zu verarbeiten. Indem Sie die Verbindungsgeschwindigkeit auf den tatsächlichen Bedarf von Standard-Audiodaten begrenzen, reduzieren Sie die Menge an Netzwerk-Interrupts, die das Betriebssystem des Targets verarbeiten muss, drastisch.
> * **Synergie mit der Kernphilosophie von Diretta:** Das gesamte Ziel des Diretta-Protokolls besteht darin, stoßweise Verarbeitung zu eliminieren und die Stromaufnahme zu stabilisieren. Eine 10-Mbit/s-Leitung fungiert als physischer Ausgleicher für den Datenfluss und verhindert die Hochgeschwindigkeits-Datenspitzen, die Stromversorgungsschwankungen verursachen.
>
> Das Ergebnis dieser „Super Purist“-Einschränkung ist ein sofort spürbares Absinken des digitalen Grundrauschens. Hörer berichten häufig von einer breiteren, entspannteren Klangbühne, einer saubereren Einschwinggeschwindigkeit im Hochtonbereich und einem allgemeinen Gefühl von analoger Leichtigkeit und Ruhe, das perfekt zu dem passt, was AudioLinux und Diretta zu erreichen versuchen.
> ***

> **Hinweis:** Sie sehen möglicherweise „buffer low“-Warnungen in den Target-Protokollen (wobei der `LatencyBuffer` auf 1 sinkt). Dies ist ein normales Verhalten aufgrund der erhöhten Serialisierungslatenz der langsameren Verbindung und führt nicht zu hörbaren Aussetzern.

### Schritt 1: Host und Target konfigurieren (EEE deaktivieren)

Energy Efficient Ethernet (EEE) kann bei manchen Hardwarekombinationen zu Verbindungsinstabilitäten führen. Wir werden einen Dienst erstellen, um EEE sowohl auf dem Host als auch auf dem Target explizit zu deaktivieren, um ein konsistentes Verhalten zu gewährleisten.

**Erstellen Sie den Deaktivierungsdienst:** *(Sowohl auf dem Host als auch auf dem Target ausführen)*

```bash
cat <<'EOT' | sudo tee /etc/systemd/system/disable-eee.service
[Unit]
Description=Disable EEE on end0 for Link Stability
After=network.target
BindsTo=sys-subsystem-net-devices-end0.device
After=sys-subsystem-net-devices-end0.device

[Service]
Type=oneshot
# Bis zu 5 Sekunden warten, bis die Schnittstelle tatsächlich als UP (aktiv) angezeigt wird
ExecStartPre=/usr/bin/bash -c 'for i in {1..5}; do if ip link show end0 | grep -q "UP"; then exit 0; fi; sleep 1; done; exit 1'
# Jetzt die Hardware-Optimierung einstellen
ExecStart=-/usr/bin/ethtool -s end0 advertise 0x03f
ExecStart=-/usr/bin/ethtool --set-eee end0 eee off
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOT

sudo systemctl daemon-reload
sudo systemctl enable --now disable-eee.service
```

### Schritt 2: Das Target markieren (Für die Qualitätssicherung)

Um sicherzustellen, dass das **Target-QA-Skript** weiß, dass es diese spezifische Konfiguration validieren soll, erstellen Sie eine Markierungsdatei auf dem Target:

```bash
sudo touch /etc/diretta-100m
```

### Schritt 3: Den Host konfigurieren (Geschwindigkeitsbegrenzung)
Wir werden auf dem **Host** einen Dienst erstellen, der diesen zwingt, *entweder* 10 Mbit/s oder 100 Mbit/s Vollduplex anzubieten, je nachdem, ob der „Super Purist“-Modus aktiviert ist. Das Target wird die Geschwindigkeitsänderung automatisch erkennen und sich anpassen.

**Erstellen Sie das Begrenzungsskript und den Dienst:** *(Nur auf dem Host ausführen)*
```bash
cat <<'EOT' | sudo tee /usr/local/bin/set-link-speed.sh
#!/bin/bash
# Verbindungsgeschwindigkeit basierend auf dem Super Purist Web-UI-Flag unter Verwendung sicherer Advertisement-Masken festlegen
FLAG_FILE="/home/audiolinux/purist-mode-webui/super_purist.flag"
INTERFACE="end0"

# WICHTIG: Bis zu 60 Sekunden warten, bis die physische Schnittstelle die Verbindungsschicht (Carrier Link Layer) initialisiert hat
echo "Synchronisierung mit dem physischen Link-Layer..."
for i in {1..60}; do
    if [ -f /sys/class/net/$INTERFACE/carrier ] && [ "$(cat /sys/class/net/$INTERFACE/carrier 2>/dev/null)" "==" "1" ]; then
        echo "Physischer Link-Layer nach $i Sekunden erkannt."
        break
    fi
    sleep 1
done

# Die Advertisement-Maske basierend auf dem Flag-Zustand anwenden
if [ -f "$FLAG_FILE" ]; then
    echo "Super Purist-Flag erkannt. Kündige 10 Mbit/s Vollduplex an..."
    /usr/bin/ethtool -s $INTERFACE advertise 0x002
else
    echo "Standard/Purist-Modus. Kündige bis zu 100 Mbit/s Vollduplex an..."
    /usr/bin/ethtool -s $INTERFACE advertise 0x00a
fi

# Plattformspezifische Behandlung der Aushandlung (Negotiation)
if grep -q "Raspberry Pi 4" /proc/device-tree/model 2>/dev/null; then
    echo "Raspberry Pi 4 erkannt. Zwingend erforderlicher Hardware-Neuaushandlungsimpuls wird ausgelöst..."
    /usr/bin/ethtool -r $INTERFACE
elif grep -q "Raspberry Pi 5" /proc/device-tree/model 2>/dev/null; then
    echo "Raspberry Pi 5 erkannt. Interner automatischer phylib-Impuls wird genutzt; manueller Reset wird übersprungen."
else
    /usr/bin/ethtool -r $INTERFACE || true
fi

echo "Verbindungsgeschwindigkeitsrichtlinie erfolgreich abgeschlossen."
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

echo "Dienst aktivieren und starten:"
sudo systemctl daemon-reload
sudo systemctl enable --now limit-speed-100m.service
```

***
> **Hinweis zur Wiedergabelatenz:**
> Sie bemerken möglicherweise eine leichte Verzögerung zwischen dem Drücken von „Play“ und dem Hören von Musik (bis zu ca. 1 Sekunde). Dies ist ein normales Verhalten. Indem wir die Verbindung auf 10 oder 100 Mbit/s begrenzen, drosseln wir absichtlich den anfänglichen Datenschub, um sicherzustellen, dass die Verbindung auf einer niedrigeren, ruhigeren Frequenz arbeitet. Das System tauscht sofortige Startzeiten gegen einen stabileren, rauschärmeren Dauerzustand während der Wiedergabe ein.
***

>
>
> ---
>
> ### ✅ Checkpoint: Netzwerk-Konfiguration überprüfen
>
> Ihre dedizierte Netzwerkverbindung ist nun für den „Purist“-Betrieb mit 100 Mbit/s konfiguriert. Um zu überprüfen, ob der Host-Dienst aktiv ist und das Target die Geschwindigkeit korrekt ausgehandelt hat (erkannt über die Markierungsdatei), kehren Sie bitte zu [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) zurück und führen Sie den universellen Befehl **System-Gesundheitscheck** sowohl auf dem Host als auch auf dem Target aus.
>
> ---

## 22. Anhang 9: Optionale Jumbo-Frames-Optimierung
Dieser Abschnitt optimiert den Transport für hohe Bandbreiteneffizienz.

#### **Schritt 1:** Schnittstellen vorbereiten

Wir müssen die Netzwerkschnittstellen vorübergehend auf die größte Jumbo-MTU zwingen, die dieser Kernel akzeptiert, um die Kernel-Unterstützung zu prüfen und den Verbindungstest vorzubereiten. Der Block versucht **10222** und fällt auf **9000** zurück; ein Treiber verweigert eine MTU oberhalb seiner eigenen Obergrenze rundweg und ändert dabei nichts, weshalb der Versuch mit dem größeren Wert zuerst nichts kostet.

**Führen Sie dies zuerst auf dem Target, dann auf dem Host aus:**

```bash
sudo sh -c 'ip link set end0 down; sleep 2; for m in 10222 9000; do ip link set end0 mtu $m 2>/dev/null && break; done; ip link set end0 up'
end0_mtu=$(ip link show dev end0 | awk '/mtu/ {print $5}')
case "$end0_mtu" in
  10222) echo "ERFOLG: Dieser Kernel akzeptiert MTU 10222. Weiter mit Schritt 2." ;;
  9000)  echo "ERFOLG: Dieser Kernel akzeptiert MTU 9000. Weiter mit Schritt 2." ;;
  *)     echo "STOPP: Dieser Kernel scheint keine Jumbo-MTU zu tragen." ;;
esac
```

*Wenn Sie entweder auf dem Host oder auf dem Target „STOP“ sehen, fahren Sie nicht fort. Ihrem Kernel fehlt der erforderliche Patch.*

*Die beiden Maschinen müssen hier nicht übereinstimmen. Dieser Schritt meldet, was der jeweilige **Kernel** akzeptiert: Beide Boards akzeptieren 10222 mit dem aktuellen LTS-Kernel, während ein Pi 4 auf einem älteren Kernel bei 9000 oder darunter stehen bleibt. Dass eine MTU akzeptiert wird, heißt nicht, dass die Verbindung sie auch trägt; deshalb legen die Schritte 2 und 3 das Paar auf die größte Stufe fest, die einen Test der Verbindung selbst besteht. Dieses Ergebnis hängt von der Verbindungsgeschwindigkeit ab: Führen Sie diese Schritte bei der Geschwindigkeit aus, mit der Sie hören, also 100 Mbit/s, wenn Sie [**Anhang 8**](#21-anhang-8-optionale-puristische-netzwerkgeschwindigkeiten) abgeschlossen haben, und mit ausgeschaltetem Super Purist. Wenn Sie diese Geschwindigkeit später ändern, führen Sie diesen Anhang erneut aus.*

---

#### **Schritt 2:** Automatische Target-Konfiguration

Melden Sie sich per SSH auf dem Target (`diretta-target`) an und fügen Sie den folgenden Block ein.

```bash
# 1. Warten, bis sich die Verbindung nach Schritt 1 beruhigt hat, dann die größte MTU ermitteln, die sie trägt
echo "Verbindungsfähigkeit wird getestet..."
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
  echo "FEHLGESCHLAGEN: Verbindung unterstützt keine Jumbo Frames. Zurücksetzen auf sichere Standardwerte."
  sudo ip link set end0 mtu 1500
  false
fi && {
  # 2. System-Netzwerkkonfiguration anwenden
  echo "/etc/systemd/network/end0.network wird konfiguriert..."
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

  # 3. Diretta-Konfiguration anwenden
  echo "Diretta-Target wird konfiguriert..."
  CONF="/opt/diretta-alsa-target/diretta_app_target_setting.inf"
  sudo sed -i '/^ExtEtherMTU=/d' $CONF
  sudo sed -i '/^EtherMTU=/d' $CONF

  echo "ExtEtherMTU=$((NEW_MTU + 14))" | sudo tee -a $CONF
  echo "EtherMTU=$NEW_MTU" | sudo tee -a $CONF
  sudo systemctl restart diretta_alsa_target
  echo "FERTIG: Target-Optimierung abgeschlossen."
}

```

---

#### **Schritt 3:** Automatische Host-Konfiguration

Melden Sie sich per SSH auf dem Host (`diretta-host`) an und fügen den folgenden Block ein. Er prüft die Verbindung, konfiguriert die dauerhaften Netzwerkeinstellungen und aktualisiert Diretta.

```bash
# 1. Warten, bis sich die Verbindung beruhigt hat, dann die größte MTU ermitteln, die sie trägt
echo "Verbindungsfähigkeit wird getestet..."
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
  echo "FEHLGESCHLAGEN: Verbindung unterstützt keine Jumbo Frames. Zurücksetzen auf sichere Standardwerte."
  sudo ip link set end0 mtu 1500
  false
fi && {
  # 2. System-Netzwerkkonfiguration anwenden
  echo "/etc/systemd/network/end0.network wird konfiguriert..."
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

  # 3. Diretta-Konfiguration anwenden
  echo "Diretta-Host wird konfiguriert..."

  # CycleTime wirkt nur, wenn der Host sein eigenes Profil verwendet. Bleibt
  # TargetProfileLimitTime ungleich null, wählt Direttas automatisches
  # Zielprofil den Zyklus und ignoriert stillschweigend jeden Wert weiter unten.
  sudo sed -i 's/^TargetProfileLimitTime=.*/TargetProfileLimitTime=0/' /opt/diretta-alsa/setting.inf

  # FlexCycle deaktivieren: festes Senderaster, Taktdrift wird über die Framegröße ausgeglichen
  sudo sed -i 's/^FlexCycle=.*/FlexCycle=disable/' /opt/diretta-alsa/setting.inf

  # Konditionale Optimierung von CycleTime und InfoCycle
  if [ "$NEW_MTU" -eq 10222 ]; then
    echo "Optimierung: MTU 10222. CycleTime bleibt bei 1500us."
    sudo sed -i 's/^CycleTime=.*/CycleTime=1500/' /opt/diretta-alsa/setting.inf
    sudo sed -i 's/^InfoCycle=.*/InfoCycle=150000/' /opt/diretta-alsa/setting.inf
  elif [ "$NEW_MTU" -eq 9000 ]; then
    echo "Optimierung: MTU 9000. CycleTime wird auf 1500us gelockert."
    sudo sed -i 's/^CycleTime=.*/CycleTime=1500/' /opt/diretta-alsa/setting.inf
    sudo sed -i 's/^InfoCycle=.*/InfoCycle=150000/' /opt/diretta-alsa/setting.inf
  elif [ "$NEW_MTU" -eq 3824 ]; then
    echo "Optimierung: MTU 3824. CycleTime wird auf 1300us gelockert."
    sudo sed -i 's/^CycleTime=.*/CycleTime=1300/' /opt/diretta-alsa/setting.inf
    sudo sed -i 's/^InfoCycle=.*/InfoCycle=130000/' /opt/diretta-alsa/setting.inf
  else
    echo "Optimierung: MTU 2032. CycleTime wird auf 696us gesetzt."
    sudo sed -i 's/^CycleTime=.*/CycleTime=696/' /opt/diretta-alsa/setting.inf
    sudo sed -i 's/^InfoCycle=.*/InfoCycle=69600/' /opt/diretta-alsa/setting.inf
  fi

  sudo systemctl restart diretta_alsa
  echo "FERTIG: Host-Optimierung abgeschlossen."
}
```

#### **Schritt 4:** Neustart, damit die MTU-Änderungen übernommen werden
Starten Sie **beide** Maschinen neu, zuerst das Target, dann den Host. Überspringen Sie das nicht: Ein Raspberry Pi 5 verweigert eine Änderung der MTU, solange `end0` aktiv ist (`networkctl reload` protokolliert `Device or resource busy`), daher wird der neue Wert von `MTUBytes` erst beim nächsten Start wirksam:
```bash
sudo sync && sudo reboot
```

*Damit ist die Einrichtung abgeschlossen. Die Boards brauchen ein bis zwei Minuten, um zurückzukommen; was folgt, erklärt, woher diese Zahlen stammen, und verlangt nichts von Ihnen.*

***
> **Hinweis zu MTU-Stufen und `CycleTime`:**
> `CycleTime` wird abgeleitet, nicht gewählt. Jeder Wert ist die entspannteste Einstellung, bei der das höchste unterstützte Format noch in eine **einzige Übertragung pro Zyklus** passt. Die Obergrenze ist `8 × floor((MTU - 2) / 8) / (2.8224 × 1.03)`, wobei 2 Byte Direttas eigener Header sind — es läuft als rohes L2 auf Ethertype `0xcb4b`, ohne IP oder UDP darunter — und 2.8224 Byte/µs die Rate von DSD256 und DXD (32 Bit, 352.8 kHz) ist; `floor` rundet die Nutzlast auf ganze 8-Byte-Stereo-Samples ab, und 1.03 ist die 3-%-Reserve, die Diretta bei deaktiviertem `FlexCycle` für Taktdrift freihält. Dieser Divisor ist bei jeder MTU bis 9000 das bindende Format; bei 10222 bindet stattdessen ein schnelleres, aus dem unter der Tabelle dargelegten Grund.
>
> All dies hängt von **`TargetProfileLimitTime=0`** ab, weshalb jeder Konfigurationsblock oben diesen Wert setzt. AudioLinux liefert `200` aus, und bei jedem Wert ungleich null überlässt Diretta die Wahl des Zyklus seinem automatischen Zielprofil: Der Host sendet dann mit einem vom Profil gewählten Zyklus und `CycleTime` bleibt vollkommen wirkungslos. Auf einer MTU-3824-Verbindung gemessen erzwingt `200` unabhängig von `CycleTime` konstante 2000 µs — genug, dass DXD zwei Übertragungen pro Zyklus benötigt und 768 kHz vier, also genau die Fragmentierung, die diese Stufen verhindern sollen. Der Preis dafür ist, dass `0` auf den automatischen Rückfall des Profils auf leichtere Verarbeitung bei hoher Host-Last verzichtet. Falls Sie diese Blöcke jemals anhand einer Standardinstallation auffrischen, behalten Sie die `0` bei.
>
> **Warum `FlexCycle` deaktiviert ist.** Aktiviert hält Diretta jeden Frame gleich groß und folgt dem Takt des Targets, indem es das Sendetiming nachführt, sodass aufeinanderfolgende Zyklen gemeinsam um mehrere Mikrosekunden driften. Deaktiviert sendet der Host auf einem festen Raster und gleicht den Taktunterschied aus, indem er gelegentlich ein Sample hinzufügt oder weglässt. Gemessen an einem Pi-5-Host und Pi-4-Target auf jeder Stufe der Tabelle unten, bei MTU 1500 mit beiden Zyklen und in Super Purist, war das feste Raster nie schlechter und senkte den Paket-Jitter bei den längeren Zyklen um das 1.5- bis 10-Fache — ein Interquartilsabstand von 4.0 µs wurde bei 1800 µs zu 0.4 µs —, ohne Underruns oder Fehler in einem der zehnminütigen Läufe. Der einzige Preis ist die 3-%-Reserve in der Formel oben, weshalb die 2032-Stufe 696 µs statt 700 µs verwendet.
>
> | Link-MTU | `CycleTime` | Obergrenze | Anmerkungen |
> | :--- | :--- | :--- | :--- |
> | 2032 | 696 µs | 696 µs | Die Obergrenze selbst; 700 µs passen in die MTU, nicht aber in die 3-%-Reserve |
> | 3824 | 1300 µs | 1312 µs | Größter runder Wert unter der Obergrenze |
> | 9000 | 1500 µs | 3093 µs | Bewusst gedeckelt; jenseits von 2000 µs nimmt der Nutzen ab |
> | 10222 | 1500 µs | 3514 µs | Gleicher Zyklus wie 9000; die zusätzlichen Bytes kaufen ein Format, keinen längeren Zyklus |
>
> Diese vier sind keine Abstufungen einer Sache und tragen hier keine Namen. Sie sind schlicht die Größen, für deren Empfang der Ethernet-Treiber eines Raspberry Pi zu dieser oder jener Zeit gepatcht wurde, zuzüglich derjenigen, die der Empfangspuffer eines Pi 5 von sich aus erlaubt. Welche davon Ihr Paar erreicht, ergibt sich aus dem Kernel, den Sie betreiben, und den Boards, die Sie besitzen; es ist nichts, was Sie auswählen. Die Schritte 2 und 3 nehmen die Größe, auf die die Verbindung antwortet, und leiten daraus die `CycleTime` ab.
>
> Eine größere MTU ermöglicht einen längeren, ruhigeren Zyklus. Bei 9000 ist nicht mehr die Arithmetik, sondern der Höreindruck ausschlaggebend.
>
> **Warum 10222 die `CycleTime` nicht weiter lockert.** Jede Stufe bis 9000 gibt ihre zusätzlichen Bytes für einen längeren, ruhigeren Zyklus aus. Diese gibt sie stattdessen für Nutzlast aus und hält den Zyklus bei 1500 µs. Was ein Zyklus tragen kann, ist `(MTU - 2) / CycleTime` Byte pro µs: **5.9987** bei MTU 9000, **6.8133** bei 10222. Stereo 32 Bit 768 kHz braucht **6.1440** und verfehlt die eine Übertragung pro Zyklus bei 9000 daher um 218 Byte und wird als zwei Frames gesendet; bei 10222 passt es mit Reserve. Nichts sonst auf dieser Plattform verlangt mehr — DSD512 und 2xDXD brauchen beide 5.6448 und passen bereits bei 9000 — diese Stufe existiert also für genau ein Format, und nur deshalb, weil dessen Aufteilung auf zwei Frames genau die Fragmentierung ist, gegen die diese Stufen gebaut wurden.
>
> **10222 ist eine Hardware-Obergrenze, keine runde Zahl.** Der `macb`-Treiber des Raspberry Pi 5 hat einen Empfangspuffer von 10240 Byte; ziehen Sie die 14 Byte Ethernet-Header und die 4 Byte FCS ab, bleiben 10222. Das ist somit die größte MTU, die ein Pi 5 überhaupt akzeptiert, und damit der höchste Wert, auf den sich ein Paar mit einem solchen Board einigen kann. Ein Pi 4 auf einem aktuellen Kernel meldet erheblich mehr — 16347 — doch dieser Leitfaden verzichtet bewusst auf diesen Spielraum: Er reicht in einen Bereich, in dem übergroße Frames still beschädigt werden, statt abgewiesen zu werden, und er kauft kein Format, das diese Plattform abspielen kann. 10222 ist die Obergrenze, die dieses Projekt unterstützt, bis sich ein Kernel darüber auf **beiden** Boards als stabil erweist.
>
> Die Stufe 10222 wurde auf dem Kernel `6.18.50-2` mit einem Pi 5 als Host und einem Pi 4 als Target bei beiden Geschwindigkeiten gemessen, die diese Modi verwenden. Bei 100 Mbit/s: 12 000 einzelne Frames mit 10194 Byte ohne einen Verlust, anhaltende Bursts mit voller Leitungsrate in beide Richtungen und kein Fehlerzähler, der sich an einem der beiden Enden bewegte. Bei 10 Mbit/s in Super Purist: weitere 2000, tausend in jede Richtung, ohne einen Verlust — mit einer Umlaufzeit von 16.607 ms in der einen und 16.617 ms in der anderen Richtung, gegenüber den 16.39 ms, die die reine Serialisierung von 10222 Byte erwarten lässt, bei Standardabweichungen von sechs und sieben Mikrosekunden. Nichts wurde je wiederholt oder erneut eingereiht, und die beiden Richtungen stimmen auf 10 µs überein. Das ist wichtig, obwohl Super Purist die Bandbreite nicht nutzen kann, denn die MTU bleibt über einen Moduswechsel hinweg bestehen: Die Verbindung bleibt bei 10222, während sie mit 10 Mbit/s läuft, also muss die Stufe dort in jedem Fall sicher sein. Auf diesem Kernel wurde sie nicht im Dauertest bei 1 Gbit/s geprüft, der Geschwindigkeit des Standardmodus auf einem System, auf dem [**Anhang 8**](#21-anhang-8-optionale-puristische-netzwerkgeschwindigkeiten) nicht angewendet wurde.
>
> **Warum 3824 und nicht 3840?** Beides ist derselbe Treiberpuffer, nur auf zwei verschiedenen Schichten gemessen — und keines von beiden war je eine Eigenschaft der Hardware. In den Kerneln der damaligen Zeit setzte der `bcmgenet`-Treiber des Raspberry Pi 4 seine RX-Ready-Schwelle auf `0xF0` in Einheiten zu 16 Byte — also einen **3840 Byte großen Empfangspuffer**. Zieht man die 2 Byte Ausrichtungs-Padding und die 14 Byte des Ethernet-Headers ab, bleiben **3824**, die größte hineinpassende L3-MTU; die 2032er-Stufe ist dieselbe Rechnung mit dem serienmäßigen 2048-Byte-Puffer.
>
> Diese Stufen existieren, weil das die größten MTUs waren, die der jeweils vorherrschende Kernel auf einem Pi 4 trug — nicht, weil das Board nicht mehr gekonnt hätte. Der AudioLinux-LTS-Echtzeitkernel trägt inzwischen einen Patch, der dieselbe Hardware weit über **3824** hinausbringt, ohne Bootloader- oder EEPROM-Änderung; wie weit, hängt jedoch vom Kernel und von der Verbindungsgeschwindigkeit ab. `6.18.50-2` und `6.18.53-1` trugen **10222** bei 100 Mbit/s. `6.18.67-1`, der LTS-Kernel in AudioLinux `550`, akzeptiert 10222 in Schritt 1 weiterhin auf beiden Boards, doch bei 100 Mbit/s kommen die größten Frames beschädigt an und werden verworfen, sodass sich die Leiter in den Schritten 2 und 3 auf **9000** einpendelt. Gemessen an einem Paar Pi 5 mit 25 Pings je Größe: Bei 100 Mbit/s kamen bei MTU 9058 alle 25 an, bei 9088 noch 8 und ab 9128 keiner mehr, während bei 10 Mbit/s und 1 Gbit/s selbst bei 10222 alle 25 ankamen. Sich mit 9000 zu begnügen kostet nur 32 Bit 768 kHz, das wieder zwei Frames pro Zyklus braucht; die `CycleTime` bleibt bei 1500 µs, und alles bis DSD512 und 2xDXD passt weiterhin in einen. Achten Sie jedoch darauf, welchen Kernel Sie installieren: Der Patch ist ungleichmäßig angekommen. Der neuere `7.1.8-1` trägt nur den 2032-Patch, sodass die Wahl von *Audiolinux last RT LTO* im Kernel-Updater einen Pi 4 zwei Stufen kostet und die `CycleTime` von 1500 µs auf 696 µs senkt. Deshalb bleiben alle vier Stufen dokumentiert: Die Schritte 2 und 3 testen die laufende Verbindung und nehmen die größte Stufe, die Ihr Kernel und Ihre Hardware tatsächlich tragen.
>
> Auf welcher Stufe Sie auch landen: Setzen Sie eine MTU niemals von Hand. Der Treiber akzeptiert Werte, die er tatsächlich nicht empfangen kann, verwirft danach still jeden Frame voller Größe und hinterlässt eine Verbindung, die zu stehen scheint, aber keine Musik trägt. Schritt 1 bestätigt die Kernel-Unterstützung, was notwendig, aber nicht hinreichend ist; erst die Ping-Leiter in den Schritten 2 und 3 findet die wirkliche Obergrenze. Diese Lücke ist größer als früher: Ein Pi-4-Kernel, der 16347 meldet, akzeptiert jeden Wert bis dorthin, darunter mehrere tausend Byte, die die Verbindung tatsächlich nicht tragen kann. (Upstream-Detail: [raspberrypi/linux#5561](https://github.com/raspberrypi/linux/issues/5561).)
>
> Der Super-Purist-Modus (Anhang 8) überschreibt diese Werte bei jeder MTU mit 1800 µs. Seine 10-Mbit/s-Verbindung beschränkt die unterstützten Formate auf DSD64 und 32 Bit, 96 kHz.
***
>
>
> ---
>
> ### ✅ Checkpoint: Netzwerk-Konfiguration überprüfen
>
> Wenn Sie die Unterstützung für Jumbo Frames für Ihre Konfiguration aktivieren konnten, ist jetzt ein guter Zeitpunkt, zu [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) zurückzukehren und den universellen Befehl **System-Gesundheitscheck** sowohl auf dem Host als auch auf dem Target auszuführen.
>
> ---

## 23. Anhang 10: Optionale System-Updates
Dieser Abschnitt bietet Anleitungen zum Anwenden von Updates auf die Raspberry Pi-Hardware, das AudioLinux-Betriebssystem und den Diretta-Software-Stack.

#### **Teil 1:** Aktualisierung des Raspberry Pi-Bootloaders (Optional)

Die Aktualisierung des Raspberry Pi-Bootloaders (EEPROM) ist nicht zwingend erforderlich und birgt gewisse Risiken. Das Aufspielen der aktuellen Firmware kann jedoch Vorteile wie niedrigere Betriebstemperaturen und sauberere Startsequenzen bieten, da die Raspberry Pi Foundation kontinuierlich Fehler behebt.

*Warnung: Stellen Sie sicher, dass Sie nur das jeweils korrekte Firmware-Image auf das entsprechende Board aufspielen. Das Flashen eines Raspberry Pi 4 mit einem Raspberry Pi 5-Bootloader (oder umgekehrt) kann schwerwiegende Folgen haben, bis hin zur dauerhaften Beschädigung (Bricking) des Boards.*

**Aktuelle Bootloader-Version überprüfen**
Bevor Sie beginnen, melden Sie sich per SSH sowohl auf dem Host als auch auf dem Target an und führen Sie den folgenden Befehl aus, um das Veröffentlichungsdatum Ihres aktuellen Bootloaders zu überprüfen. Notieren Sie sich diese Daten, um das Update später verifizieren zu können.

```bash
vcgencmd bootloader_version
```

*(Achten Sie auf das Datum in der ersten Zeile der Ausgabe).*

**Das Update-Medium vorbereiten**
Sie benötigen eine leere microSD-Karte, ein SD-Kartenlesegerät und die offizielle Raspberry Pi Imager-Software auf Ihrem Computer.

1. Öffnen Sie den Raspberry Pi Imager. Klicken Sie auf **CHOOSE DEVICE** und wählen Sie das spezifische Raspberry Pi-Board aus, das Sie aktualisieren möchten.

   ![Raspberry Pi 5 Gerät auswählen](images/01-rpi-dev.png)

2. Klicken Sie auf **CHOOSE OS**, scrollen Sie in der Liste nach unten und wählen Sie **Misc utility images**.

   ![Misc Utility Images auswählen](images/02-rpi-misc.png)

3. Wählen Sie **Bootloader**. *(Hinweis: Das Menü zeigt die in Schritt 1 ausgewählte Pi-Familie an).*

   ![Select Bootloader for Pi 5 Family](images/03-rpi-bl.png)

4. Wählen Sie **SD Card Boot**.

   ![Select SD Card Boot](images/04-rpi-sd.png)

5. Klicken Sie auf **CHOOSE STORAGE**, wählen Sie Ihre leere microSD-Karte aus, klicken Sie auf **NEXT** und schreiben Sie das Image.

*Wichtig: Wenn Ihr Target ein Raspberry Pi 5 und Ihr Host ein Raspberry Pi 4 ist (oder eine andere gemischte Kombination), können Sie dieselbe Update-Karte nicht wiederverwenden. Sie müssen zu Ihrem Computer zurückkehren und eine neue Update-microSD-Karte speziell für den zweiten Board-Typ flashen, bevor Sie fortfahren.*

**Das Hardware-Update durchführen**

1. Fahren Sie beide Rechner sicher herunter. Fahren Sie das Target zuerst herunter, dann den Host (`sudo poweroff`).
2. Trennen Sie die Stromkabel von beiden Geräten.
3. Entfernen Sie die primären Boot-microSD-Karten aus beiden Geräten und legen Sie sie sicher beiseite.
4. Setzen Sie die frisch vorbereitete Update-microSD-Karte vorsichtig in das Board ein (stellen Sie sicher, dass die goldenen Kontakte zur Unterseite des Raspberry Pi-Boards zeigen).
5. Schließen Sie den Strom wieder an das Board an.
6. Beobachten Sie die Aktivitäts-LEDs auf dem Board. Warten Sie, bis die grüne LED beginnt, in einem schnellen, kontinuierlichen Rhythmus zu blinken (dies dauert normalerweise etwa 10 Sekunden). Das gleichmäßige Blinken zeigt an, dass der EEPROM-Flash-Vorgang abgeschlossen ist.
7. Trennen Sie den Strom vom Board.
8. Entfernen Sie die Update-microSD-Karte und setzen Sie Ihre ursprüngliche Boot-microSD-Karte wieder ein.
9. Schließen Sie den Strom wieder an die Systeme an. **Schalten Sie zuerst den Host ein, dann das Target.**

Sobald die Systeme vollständig hochgefahren und erreichbar sind, führen Sie die Bootloader-Versionsprüfung auf jedem Computer erneut aus, um zu bestätigen, dass sich die Bootloader-Daten auf das vom Imager geschriebene Veröffentlichungsdatum verschoben haben. Wenn Ihr Host und Ihr Target unterschiedliche Board-Typen verwenden (z. B. RPi4 und RPi5), werden sich die Versionen wahrscheinlich unterscheiden. Das ist völlig in Ordnung.

```bash
vcgencmd bootloader_version
```

---

#### **Teil 2:** AudioLinux- und Diretta-Software aktualisieren

Der Systemaktualisierungsprozess erfordert eine strikte Reihenfolge, um sicherzustellen, dass der angepasste Kernel, die Compiler-Toolchains und der ALSA-Daemon perfekt synchronisiert bleiben.

#### Führen Sie nun die Updates durch
1. Starten Sie das AudioLinux-Konfigurationstool, indem Sie `menu` an der Eingabeaufforderung eingeben.
2. Navigieren Sie zum Menü **Install/Update menu** und wählen Sie **UPDATE System**.
3. Wählen Sie im selben Menü **Install/Update menu** die Option **UPDATE menu**.
   *(Hinweis: Sie müssen die E-Mail-Adresse eingeben, die für Ihren AudioLinux-Kauf verwendet wurde, sowie den spezifischen Benutzernamen und das Passwort, die Piero für den Download des AudioLinux-Images bereitgestellt hat).*
4. Wählen Sie **SELECT/UPDATE kernel**. Wählen Sie die genaue Kernelversion, die zuvor in [**Schritt 4**](#44-system--und-menü-updates-ausführen) empfohlen wurde.
5. Wenden Sie den `motd`-Fix aus [**Abschnitt 5.1**](#51-den-diretta-host-vorkonfigurieren) erneut auf dem **Host** an.
6. Wenden Sie den `sudoers`-Patch aus [**Abschnitt 7.2**](#72-die-priorität-der-sudoers-regeln-korrigieren) erneut auf **sowohl** dem Target als auch dem Host an.
7. Starten Sie zuerst das Target neu, gefolgt vom Host. Wenn Sie [**Anhang 9**](#22-anhang-9-optionale-jumbo-frames-optimierung) abgeschlossen haben, führen Sie ihn jetzt vollständig erneut aus, bevor Sie fortfahren: Ein neuer Kernel kann eine kleinere MTU tragen als die von Ihnen konfigurierte, und bis dahin können große Übertragungen über die Verbindung hängen bleiben und die Musik stumm bleiben.
8. Sobald das System wieder online ist, führen Sie das Skript „Configure Compatible Compiler Toolchain“ aus [**Schritt 8**](#8-installation-und-konfiguration-der-diretta-software) sowohl auf dem Target als auch auf dem Host erneut aus.
9. Führen Sie auf dem **Target** den in [**Abschnitt 8.1**](#81-auf-dem-diretta-target) beschriebenen Diretta-Installations-/Aktualisierungsschritt aus.
10. Führen Sie auf dem **Host** den in [**Abschnitt 8.2**](#82-auf-dem-diretta-host) beschriebenen Diretta-Installations-/Aktualisierungsschritt aus.
11. Starten Sie zuerst das Target neu, gefolgt vom Host.
>
>
> ---
>
> ### ✅ Checkpoint: System-Gesundheit und Regressionstests
>
> Nach Abschluss der Aktualisierungssequenz müssen Sie die Stabilität der Audio-Pipeline überprüfen, um sicherzustellen, dass während des Upgrades keine Software- oder Konfigurationsregressionen aufgetreten sind.
>
> 1. Öffnen Sie Roon, warten Sie auf die Rückkehr der Netzwerkzone und spielen Sie mindestens einige Sekunden Musik ab, um die Verbindung der Transportschicht zu überprüfen und die Hardware-Zähler in Bewegung zu setzen.
> 2. Verbinden Sie sich per SSH mit dem **Target** und kehren Sie vorübergehend in den Standard-Modus zurück, damit Diagnose-Skripte den Datenverkehr ungehindert über die Verbindung prüfen können:
>    ```bash
>    purist-mode --revert
>    ```
> 3. Führen Sie das universelle **System Health Check** QA-Skript aus [**Anhang 5**](#18-anhang-5-system-gesundheitschecks) sowohl auf dem Host als auch auf dem Target aus.
> 4. Überprüfen Sie sorgfältig die Ausgabe und beheben Sie alle isolierten Thread-Affinitäts- oder Prioritätsprobleme, die vom Skript erkannt wurden.
>
> ---

---

#### **Teil 3:** USB-Stromgrenzen überschreiben (nur Raspberry Pi 5)

Wenn Sie einen Raspberry Pi 5 verwenden und ihn mit einem erstklassigen Netzteil eines Drittanbieters (z. B. iFi SilentPower iPower Elite 5V oder ein lineares Netzteil mit 5A Nennstrom) anstelle des offiziellen Raspberry Pi 27W- oder 45W-USB-C-Netzteils betreiben, verhandelt der Pi standardmäßig sichere 5V/3A. Dadurch wird die kombinierte Stromaufnahme über alle vier USB-Anschlüsse hinweg auf 600mA begrenzt.

Dies ist für reine Audio-Transporte in der Regel belanglos, aber wenn Sie wissen, dass Ihr Netzteil kontinuierlich mindestens 5A bei 5V liefern kann, können Sie diese Einschränkung sicher umgehen.

**Führen Sie diesen Befehl aus, um den Override an Ihre Boot-Konfiguration anzuhängen:**

```bash
if ! grep -q "^usb_max_current_enable=" /boot/config.txt; then
  echo "usb_max_current_enable=1" | sudo tee -a /boot/config.txt
  sudo sync && sudo reboot
else
  echo "Optimierung in /boot/config.txt bereits vorhanden. Konfiguration wird übersprungen."
fi
```
