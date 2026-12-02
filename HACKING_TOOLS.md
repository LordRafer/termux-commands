# Security & Network Testing Tools in Termux

> **Ethics first.** Only test systems you own, or where you have explicit
> written permission. Unauthorized scanning, brute-forcing, or exploitation is
> illegal. This page is a reference for lab and defensive work, not a tutorial
> for attacking other people's systems.

---

## What actually installs with `pkg`

Verified **2026-12-02** against the official `termux-main` and `termux-x11`
repositories (aarch64):

| Tool | `pkg install`? | Notes |
|---|---|---|
| `nmap` | ✅ yes | `pkg install nmap` — network scanner |
| `masscan` | ❌ no | Not packaged; build from source or use a Kali container |
| `hydra` | ❌ no | Not packaged; build from source or use a Kali container |
| `john` | ❌ no | Not packaged; build from source or use a Kali container |
| `hashcat` | ❌ no | Not packaged; needs OpenCL — impractical on most phones |
| `nikto` | ❌ no | Not packaged; it is a Perl script, can be run from source |
| `sqlmap` | ❌ no | Not packaged; it is a Python tool, can be run from a clone |
| `aircrack-ng` | ❌ no | Not packaged; needs a supported Wi-Fi adapter (usually USB) |
| `metasploit` | ❌ no | **`pkg install metasploit` fails** — use Kali in `proot-distro` |
| `tshark` | ❌ no | Not packaged; use `tcpdump` from source or a Kali container |

Third-party repositories (for example TUR) may package some of these. Check
`pkg search <name>` before assuming a tool is available, and read the package
description — “available” does not mean “works with your hardware”.

---

## `nmap` — network scanning

The only one of the classic scanners that is officially packaged.

```bash
pkg install nmap
```

Scan your own local network:

```bash
nmap -sn 192.168.1.0/24        # host discovery, no port scan
nmap -sV 192.168.1.1           # service/version detection on your router
nmap -p 22,80,443 192.168.1.1  # specific ports
```

**Output (Snippet)**

```
Starting Nmap 7.99 ( https://nmap.org )
Nmap scan report for 192.168.1.1
Host is up (0.0050s latency).
PORT    STATE    SERVICE
22/tcp  open     ssh
80/tcp  open     http
```

> Scan only networks you own or have permission to test. On Android, raw
> packet features may be limited; Nmap falls back to connect scans.

---

## `masscan` — fast port scanning

Not in the Termux repositories. Build from source if you need it, or run it
inside a Kali/Parrot container:

```bash
proot-distro install kali
proot-distro login kali
sudo apt update && sudo apt install masscan
```

On a phone, `masscan` is CPU-bound and will heat the device; `nmap` is usually
the better choice.

---

## `hydra` — password auditing

Not packaged. For authorized testing of **your own** services, run it from
Kali in `proot-distro`:

```bash
pkg install proot-distro
proot-distro install kali
proot-distro login kali
sudo apt install hydra
```

Example against a lab machine you control:

```bash
hydra -l admin -P passwords.txt ssh://192.168.1.50
```

---

## `john` and `hashcat` — password cracking

Neither is packaged for Termux. `john` can be compiled from source; `hashcat`
needs OpenCL and a real GPU, so it is not practical on a phone. Use a desktop
or a cloud GPU box for real work, and only on hashes you are authorized to
test.

```bash
# Inside a Kali proot-distro:
sudo apt install john
john --wordlist=wordlist.txt hashes.txt
```

---

## `nikto` — web server scanning

Not packaged. It is a Perl script, so you can clone and run it:

```bash
pkg install git perl
git clone https://github.com/sullo/nikto.git
cd nikto
perl program/nikto.pl -h http://your-lab-host
```

Only scan hosts you own or have written permission to test.

---

## `sqlmap` — SQL injection testing

Not packaged. It is a Python tool:

```bash
pkg install python git
git clone --depth 1 https://github.com/sqlmapproject/sqlmap.git
cd sqlmap
python sqlmap.py -u "http://your-lab-host/page?id=1" --batch
```

Use it against your own application or a deliberately vulnerable lab target
(for example DVWA or Juice Shop running locally).

---

## `aircrack-ng` — Wi-Fi auditing

Not packaged, and it requires a Wi-Fi adapter that supports monitor mode —
most phones' internal Wi-Fi chip does not. A USB adapter with a supported
chipset (for example Atheros) is the usual route. Install inside Kali:

```bash
sudo apt install aircrack-ng
```

Auditing networks you do not own is illegal in most jurisdictions.

---

## `metasploit` — exploitation framework

`pkg install metasploit` **does not work**: the package does not exist in the
official Termux repositories. Run it inside a Kali container instead:

```bash
pkg install proot-distro
proot-distro install kali
proot-distro login kali
sudo apt update && sudo apt install metasploit-framework
msfconsole
```

This is a heavy install (several GB) and runs CPU-only. Use it only in a lab
you control.

---

## OSINT and packet analysis

- **OSINT** tools such as `theHarvester`, `amass`, and `subfinder` are mostly
  Python/Go programs. Install them inside a container or with `pip`/`go`, and
  respect the terms of service of the services you query.
- **Packet analysis**: `tshark` is not packaged. Build `tcpdump` from source,
  or use `tshark` inside Kali. Capturing traffic on networks you do not own
  is illegal.

---

## A safe lab setup

1. Use `proot-distro` with Kali or Parrot for the tools that are not packaged.
2. Keep the lab on your own LAN or a virtual network you control.
3. Do not scan public IP ranges, your ISP, your employer, or any network you
   have not been explicitly authorized to test.
4. Log what you do; stop if you are unsure whether you have permission.
