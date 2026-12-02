# 🛡️ Cybersecurity / SOC / IT Helpdesk — Complete Roadmap

> Written for someone starting from near-zero, asking: *Can I actually pull this off?*
> Short answer: **Yes — if you treat it like a job before you have the job.**

---

## Table of Contents
1. [Reality Check](#reality-check)
2. [The Skill Tree (visual)](#1-the-skill-tree)
3. [Mind Map (visual)](#2-mind-map)
4. [Timeline — Hypothetical vs Realistic](#3-timeline)
5. [Path A: SOC Analyst](#4-path-a-soc-analyst)
6. [Path B: IT Helpdesk (the "backdoor" entry)](#5-path-b-it-helpdesk)
7. [Certs — which, when, and what they cost](#6-certs)
8. [Breaking into CTF & Bug Bounty while learning](#7-ctf--bug-bounty)
9. [The 6-Month "I NEED a Job" Sprint](#8-the-6-month-sprint)
10. [Home Lab & GitHub Projects](#9-home-lab--github-projects)
11. [Open Source Contribution](#10-open-source-contribution)
12. ["Can I really pull it off?"](#11-can-i-really-pull-it-off)

---

## Reality Check

Before the roadmap, the honest stuff:

- **Nobody gets hired for certifications alone.** Certs get you past HR filters; projects, home labs, and proof-of-work get you the offer.
- **The entry-level market is crowded.** The way through it is being *verifiably hands-on*: a GitHub with real work, a blog explaining what you learned, a home lab you can talk about in an interview for 15 minutes straight.
- **IT Helpdesk → Sysadmin → Security is a completely legitimate and common path.** Many SOC analysts started answering "have you tried turning it off and on again."
- You do **not** need to code well. You need to read code without panicking and script boring things (Python, Bash, PowerShell).
- Consistency beats intensity. 2 focused hours/day for 12 months beats 12-hour weekend binges that burn out in 3 weeks.

---

## 1. The Skill Tree

```
                                    ┌─────────────────────────┐
                                    │   TIER 0: FOUNDATIONS   │
                                    │  (Weeks 1-8)            │
                                    └────────────┬────────────┘
                                                 │
              ┌──────────────────┬───────────────┼────────────────┬──────────────────┐
              ▼                  ▼               ▼                  ▼                  ▼
     ┌───────────────┐  ┌───────────────┐  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐
     │ HOW COMPUTERS │  │ HOW NETWORKS  │  │ HOW THE WEB  │  │ HOW LINUX    │  │ HOW WINDOWS   │
     │  WORK         │  │  WORK         │  │  WORKS       │  │  WORKS       │  │  WORKS (AD)   │
     ├───────────────┤  ├───────────────┤  ├──────────────┤  ├──────────────┤  ├───────────────┤
     │ • What is an  │  │ • TCP/IP, DNS │  │ • HTTP/HTTPS │  │ • File system │  │ • Users/Groups│
     │   OS, process │  │ • OSI model   │  │ • Cookies,   │  │ • Bash basics│  │ • AD, GPO,    │
     │ • Filesystems│  │ • Subnetting  │  │   sessions   │  │ • Permissions│  │   shares      │
     │ • RAM vs disk │  │ • Ports/protos│  │ • APIs, JSON │  │ • Services   │  │ • Event Logs  │
     │ • Virtualizn  │  │ • Firewalls,  │  │ • What a     │  │ • SSH        │  │ • PowerShell  │
     │ • CLI basics │  │   NAT, DHCP   │  │   "request"  │  │   basics      │  │   basics      │
     └───────┬───────┘  │   is         │  └──────┬───────┘  └──────┬───────┘  └───────┬───────┘
             │          └───────┬───────┘        │                 │                  │
             └──────────────────┴────────┬───────┴─────────────────┴──────────────────┘
                                         ▼
                                    ┌─────────────────────────┐
                                    │   TIER 1: CORE SKILLS   │
                                    │  (Months 2-5)           │
                                    └────────────┬────────────┘
                                                 │
         ┌───────────────────┬────────────────────┼────────────────────┬────────────────────┐
         ▼                   ▼                    ▼                    ▼                    ▼
┌────────────────┐  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│ NETWORKING     │  │ LINUX          │  │ SECURITY       │  │ SCRIPTING      │  │ SOC FUNDAMENTALS│
│ DEPTH          │  │ DEPTH          │  │ CONCEPTS       │  │                │  │                │
├────────────────┤  ├────────────────┤  ├────────────────┤  ├────────────────┤  ├────────────────┤
│ • Wireshark    │  │ • Log analysis │  │ • CIA triad    │  │ • Python: read │  │ • SIEM concepts│
│ • nmap         │  │ • Cron, systemd│  │ • Threat types │  │   files, parse │  │   (Splunk,     │
│ • tcpdump      │  │ • Web/app      │  │ • Encryption  │  │   logs, requests│  │   Elastic/     │
│ • Network      │  │   servers      │  │ • Malware 101  │  │   to APIs      │  │   MS Sentinel) │
│   topologies   │  │ • Hardening    │  │ • Phishing,    │  │ • Bash loops  │  │ • Log sources: │
│ • Packet       │  │ • SELinux/     │  │   social eng. │  │ • PowerShell   │  │   Win Event,   │
│   analysis     │  │   AppArmor 101 │  │ • Vuln classes │  │   automation  │  │   Syslog, FW,  │
└───────┬────────┘  └───────┬────────┘  └───────┬────────┘  └───────┬────────┘  │   EDR, proxy  │
        │                   │                   │                   │           │ • MITRE ATT&CK │
        └───────────────────┴─────────┬─────────┴───────────────────┴───────────┴───────┬────────┘
                                      ▼                                                       │
                                 ┌──────────────────┐                                        │
                                 │  TIER 2: LABS    │◄──────────────────────────────────────┘
                                 │ (Months 4-8)     │
                                 ├──────────────────┤
                                 │ TryHackMe (first)│
                                 │ HackTheBox (next)│
                                 │ Home lab (always)│
                                 │ First CTFs       │
                                 └────────┬─────────┘
                                          ▼
                              ┌───────────────────────┐
                              │   TIER 3: BRANCH      │
                              └───────────┬────────────┘
              ┌───────────────────────────┼───────────────────────────┐
              ▼                           ▼                           ▼
     ┌─────────────────┐       ┌──────────────────┐       ┌──────────────────┐
     │ SOC ANALYST     │       │ IT HELPDESK/     │       │ OFFENSIVE (later)│
     │                 │       │ SYSADMIN ROUTE   │       │                  │
     │ • SIEM queries  │       │ • Ticketing      │       │ • Bug bounty     │
     │ • Alert triage  │       │   (Jira/GLPI)    │       │   (month 9-12+)  │
     │ • IR basics     │       │ • AD admin       │       │ • Webapp pentest│
     │ • EDR/XDR       │       │ • M365 admin     │       │   (PNPT/OSCP    │
     │ • Threat hunting│       │ • GPO, printers  │       │   territory)    │
     │ • MS Sentinel / │       │   networks       │       │                  │
     │   Elastic stack │       │ • Help real users│       │                  │
     └─────────────────┘       └──────────────────┘       └──────────────────┘
```

---

## 2. Mind Map

```mermaid
mindmap
  root((Break Into<br/>Cybersecurity))
    Foundations
      Networking (TCP/IP, DNS, OSI)
      Linux CLI
      Windows & Active Directory
      Basic scripting (Python/Bash)
    Certifications
      IT Entry
        CompTIA A+
        CompTIA Network+
        Google IT Support
      SOC Track
        CompTIA Security+
        BTL1 (Blue Team Level 1)
        CySA+ / SC-200
        SC-900 (quick win)
      Advanced (later)
        PNPT / OSCP
        GCIH / GCIA
    Hands-On Practice
      TryHackMe (beginner)
      HackTheBox Academy
      LetsDefend / CyberDefenders (SOC sims)
      Home Lab
        Virtualized AD network
        SIEM (Elastic/Wazuh)
        pfSense firewall
        Vulnerable VMs (Metasploitable, DVWA)
      CTFs
        picoCTF (start here)
        HackTheBox CTFs
        TryHackMe CTF rooms
      Bug Bounty (later)
        PortSwigger Web Security Academy
        OWASP Top 10
        First bounty: low-severity findings
    Proof of Work
      GitHub projects
      Blog / write-ups
      LinkedIn presence
      Home lab documentation
    Soft Skills
      Communication
      Ticket writing
      Explaining tech to non-tech
    The Job Hunt
      Helpdesk → SOC (common path)
      SOC L1 direct (harder)
      Internships / apprenticeships
      Volunteer (non-prots, OpenSSF)
      Networking: Discords, local meetups, BSides
```

```mermaid
timeline
    title The 12-Month Arc
    Month 1-2 : Foundations : A+ / Network+ material : Linux + Windows basics
    Month 3-5  : Security+ prep : TryHackMe beginner paths : Python basics
    Month 5-8  : BTL1 / SOC skills : LetsDefend alerts : Home lab build : First CTFs
    Month 8-12 : Apply aggressively : Internships / helpdesk : Bug bounty starts paying off
```

---

## 3. Timeline

### Hypothetical (unemployed, 6-8 hrs/day, no life)
| Milestone | Time |
|---|---|
| Foundations (networking + Linux + Windows) | 6 weeks |
| Security+ ready | 3 months |
| TryHackMe Jr Penetration Tester / SOC Level 1 path done | 4 months |
| BTL1 / first cert stack complete | 5 months |
| Job-ready for helpdesk / junior SOC | 5-6 months |

### Realistic (working or studying, 1.5-3 hrs/day)
| Milestone | Time |
|---|---|
| Foundations | 2-3 months |
| Security+ | 5-6 months |
| SOC hands-on path (TryHackMe + LetsDefend) | 7-8 months |
| BTL1 | 8-9 months |
| First job (usually helpdesk, sometimes SOC L1) | 8-14 months |

**The realistic timeline assumes you miss days, get stuck for a week on subnetting, and restart your momentum twice. That's normal.**

---

## 4. Path A: SOC Analyst

**What the job actually is:** You sit in a queue of security alerts. You investigate each one (is this real, or is it the intern clicking a phishing test again?), escalate real incidents, and tune the noisy rules. It's 70% investigation, 20% documentation, 10% firefighting.

### Ordered steps
1. **Networking fundamentals** — you cannot triage alerts without understanding what a connection is. (Professor Messer Network+ videos, free)
2. **Windows & Linux** — most alerts are "suspicious PowerShell" or "weird Linux process." You need to read those without Googling every token.
3. **Security+ (SY0-701)** — the HR door-opener. Not optional for SOC applications without a degree.
4. **Log analysis hands-on** — TryHackMe "SOC Level 1" path, LetsDefend (simulates a real SOC queue), CyberDefenders (blue-team CTFs).
5. **One SIEM, learned properly** — pick Elastic or Microsoft Sentinel (free tiers exist). Build detections, not just dashboards.
6. **MITRE ATT&CK** — learn to map an alert to a technique. This is interview gold: *"That PowerShell alert maps to T1059.001, and here's how I'd validate it."*
7. **BTL1 (Blue Team Level 1)** — cheap (~$250), hands-on, respected by SOC hiring managers. Your best cert value-per-dollar.
8. Later: SC-200 (if Microsoft-shop) or CySA+.

### SOC-focused certs in order
`Security+ → BTL1 → (CySA+ or SC-200) → eventually GCIH/GCIA if an employer pays`

---

## 5. Path B: IT Helpdesk

**Why this path is underrated:** SOC teams promote from within. A helpdesk tech at a company with a security team who shows interest, learns the SIEM, and befriends the analysts is a *known quantity* — infinitely easier to hire than a stranger.

### Ordered steps
1. **CompTIA A+** — the classic helpdesk cert. Two exams. If you already tinker with computers, skim it and pass fast.
   - *Cheaper alternative:* Google IT Support Professional Certificate (Coursera, ~$49/mo) — lighter but recognized.
2. **Network+** — separates you from the "I reset passwords" crowd.
3. **Windows / M365 admin basics** — most helpdesk jobs are Microsoft shops. Learn AD users/groups, Exchange/O365 admin, Intune basics.
4. **Ticketing + customer soft skills** — practice writing a proper ticket: symptom, scope, what you tried, what you escalated. This IS the interview test.
5. **Security+** — do it while employed. Now you're the helpdesk tech with security knowledge → internal transfer candidate.
6. **Keep doing the SOC labs in parallel (Tier 2 above).**

### Helpdesk certs in order
`A+ (or Google IT Support) → Network+ → Security+ → ITIL Foundation (optional)`

---

## 6. Certs

| Cert | Track | Cost | Study time | Worth it? |
|---|---|---|---|---|
| **Google IT Support** | Helpdesk | ~$49/mo × 2-3 | 4-6 wks | Good gentle start |
| **CompTIA A+** | Helpdesk | ~$470 (2 exams) + labs | 6-10 wks | Yes, for helpdesk |
| **CompTIA Network+** | Both | ~$370 | 8-10 wks | Yes, both tracks |
| **CompTIA Security+** | Both | ~$400 | 8-12 wks | **Yes — the keystone** |
| **SC-900** | SOC (Microsoft) | ~$99 | 1-2 wks | Cheap quick win for the resume |
| **BTL1** | SOC | ~$250 | 4-8 wks | **Best value for SOC hands-on** |
| **CySA+** | SOC | ~$390 | 3 mo | Good, but BTL1 first |
| **SC-200** | SOC | ~$165 | 2-3 mo | Yes if targeting MS-Sentinel SOCs |
| **PNPT** | Offensive | ~$500 | 3-5 mo | Only after employed, going red team |
| **OSCP** | Offensive | ~$1,700+ | 6-12 mo | The pentest gold standard — later |

**Money-saving rules:**
- Professor Messer (YouTube) = free full course for every CompTIA exam
- Buy exam vouchers on sale (CompTIA runs discounts constantly), never pay full price blindly
- Don't buy 6 certs. **3-4 well-chosen certs + a GitHub beats 8 certs and nothing else.**

---

## 7. CTF & Bug Bounty

### "At what stage can I start CTFs / hacking labs?"
**Stage 0. Literally now.** The mistake is waiting until you feel ready — you never will.

But structure it like this:

| Your level | Where to play | What you'll be able to do |
|---|---|---|
| Week 1+ | **TryHackMe "Pre-Security" + "Intro to Cyber Security" paths** | Follow guided rooms, learn terms |
| Month 2+ | **TryHackMe "Cyber Security 101", "Linux Fundamentals", "Network Fundamentals"** | First "hacks" (guided) |
| Month 3-4 | **picoCTF (pico.gtfst) — easiest real CTF**, TryHackMe "Jr Penetration Tester" path | Solve beginner flags solo |
| Month 4-6 | **HackTheBox Academy**, first *live* CTF events (jeopardy-style, team up with strangers on Discord) | Solve 20-30% of a beginner CTF |
| Month 6+ | **Regular HTB, OverTheWire Narnia/Bandit** | Mid-level CTFs, start specializing (web, forensics, reversing) |

**Level you need to start CTFs:** ability to use a Linux terminal, run `nmap`, read an HTTP response, and Google for 40 minutes without giving up. That's ~1-2 months in.

### Skill checklist before your first "real" CTF
- [ ] Comfortable in a Linux shell (cd, grep, find, nc, ssh)
- [ ] Can use nmap and understand the output
- [ ] Know what an HTTP request/response looks like raw
- [ ] Can write a 20-line Python script
- [ ] Know basic encoding (base64, hex)
- [ ] Have completed 15+ TryHackMe rooms solo

### Bug Bounty — the honest version
Bug bounty is **not** an entry point. It's a mid-game. Here's the real ladder:

1. **Prerequisites (months 4-6):** networking, Linux, HTTP in depth, JavaScript basics
2. **Learn web vulns properly (months 6-9):** [PortSwigger Web Security Academy](https://portswigger.net/web-security) — free, world-class. Do ALL the apprentice labs. This is non-negotiable.
3. **OWASP Top 10** — understand each one by exploiting it in DVWA / bWAPP, not by memorizing
4. **Practice platforms:** HackTheBox (web challenges), TryHackMe "OWASP Top 10" room, then **a dedicated lab:** PortSwigger again, or self-hosted vuln apps (DVWA, Juice Shop)
5. **First programs (month 9-12):** HackerOne / Bugcrowd — filter for **new, low-volume programs** with wide scope. Ignore Google/Facebook/Apple for your first year. Expect your first accepted report ~2-4 months after starting on programs, and it will be a low-severity payout ($50-500).
6. **Realistic income expectation: $0 for the first 6-12 months of doing it.** The first bounty is the barrier; after 2-3 valid reports, you understand what a real bug looks like and the rate picks up. Some people never earn anything; it's a skill on top of a skill, not a job.

> **Bug bounty is a great learning accelerator and a terrible income plan.** Do it for the learning; get income from a job.

---

## 8. The 6-Month Sprint

*"If I absolutely need a job/internship in 6 months, in what order?"*

**The strategy: target helpdesk / junior IT / internships aggressively at month 4, SOC in parallel if luck strikes.**

### Month 1 — Foundations (aggressive)
- TryHackMe Pre-Security + Linux Fundamentals 1-3 (fast)
- Networking: Professor Messer Network+ playlist (watch at 1.5x, take notes)
- Start your GitHub **today** (empty repo called `cyber-lab-notes` is fine — it will grow)
- Set up LinkedIn, follow 30 security people, post once a week about what you're learning
- **Start applying to internships NOW** (long cycles, low standards, you lose nothing)

### Month 2 — Certify the basics
- Finish Network+ material; take the exam if budget allows (or defer, see below)
- Windows: TryHackMe AD basics, learn Event Viewer
- Build home lab v1 (see projects section): 1 Windows VM + 1 Linux VM, get them talking
- Python: automate something dumb (rename 100 files, parse a log)

### Month 3 — Security+ sprint
- Professor Messer Security+ course, all of it, plus practice exams (use the official CompTIA practice + cheap third-party like ExamCompass) until you consistently score 80%+
- Take Security+ this month if you can afford it. **If you can only afford ONE cert, it's this one.**
- Keep 30 min/day of TryHackMe so hands-on doesn't die during theory

### Month 4 — Go visible, go public
- TryHackMe SOC Level 1 path starts
- LetsDefend: triage your first simulated alerts
- **Write 2-3 blog posts / GitHub write-ups:** "How I built my SIEM," "How I investigated my first phishing alert on LetsDefend"
- **Apply to helpdesk jobs seriously now** (10/week, tailored, mention Security+ and lab work)
- Family/friends' businesses: offer free "IT support + security checkup" → becomes real experience + a reference

### Month 5 — The SOC push
- BTL1 if budget allows, otherwise LetsDefend + CyberDefenders blue-team labs (cheap/free)
- Home lab v2: SIEM ingesting logs from your VMs, write 5 detections, document them
- CTF: play 1 beginner event (picoCTF or a local university's)
- Interviews: practice the 10 standard helpdesk questions out loud; for SOC, prepare to explain your home lab in a story
- Apply to: helpdesk, desktop support, NOC (network operations center — very SOC-adjacent), MSPs (managed service providers — they hire juniors constantly)

### Month 6 — Convert
- Interview season: expect helpdesk offers first; take one
- If a SOC L1 / security intern role appears, your lab + blog + certs are the differentiator
- Don't stop: the day you start the helpdesk job, your new mission is the internal transfer to security in 9-18 months

### The single most important rule of the sprint
> **The job you get at month 6 does not have to be the job. It has to be a job adjacent to the job.** Helpdesk → SOC. NOC → SOC. MSP → anything. You're buying a foothold, not a destination.

---

## 9. Home Lab & GitHub Projects

**Rule: a project you can't explain in an interview isn't finished.** Every project below ends with a README that answers *why, how, what I'd do differently.*

### Beginner (months 1-3)
1. **Home network map + security audit** — nmap your own network, document every device, identify risks, write it up. *Skills: networking, nmap, docs.*
2. **Virtual SOC-in-a-box** — VirtualBox/Proxmox: 1 Windows VM + 1 Linux VM + Wazuh (free SIEM) collecting logs. Detect a brute-force you launch from a third VM. *Skills: SIEM, logging, detection.*
3. **Phishing email analyzer (Python)** — script that parses an .eml file, extracts headers, URLs, attachments, checks URLs against a blocklist. *Skills: Python, email protocols.*
4. **Password audit lab** — use hashcat on practice hashes, document speed differences by hash type, write up why bcrypt > MD5. *Skills: crypto, CLI tools.*

### Intermediate (months 3-6)
5. **Attacker vs. Defender lab** — VM running Metasploitable/DVWA, you attack it, while your SIEM/EDR (Wazuh) catches you. Write detection rules for each attack. **This project alone is interview goldmine material.**
6. **pfSense firewall lab** — build network segments (home/lab/DMZ), firewall rules between them, log the traffic. *Skills: firewalling, segmentation.*
7. **Active Directory home lab** — 1 DC + 2 clients, users/GPOs; then run a simulated attack (e.g., from popular AD labs like "GOAD" later) and catch it in logs. *Skills: AD — the #1 enterprise skill.*
8. **Threat-hunting notebook** — public log datasets (Elastic sample, "BOTS" datasets) + Jupyter + pandas: hunt for anomalies, document findings. *Skills: Python, hunting.*

### Portfolio-boosting (any time)
9. **CTF write-ups repo** — every CTF you solve, write the walkthrough. Recruiters and hiring managers *do* read these.
10. **Nmap/network automation tool** — small Python CLI that scans a subnet and outputs a clean report. Star it, share it.
11. **(You already have one!)** Your Smart Parking System — put an "Attack Surface Analysis" doc in it: what endpoints exist, which would be juicy targets, how you'd harden them. Instant "secure thinking" evidence.

---

## 10. Open Source Contribution

### What it looks like (concrete examples, easiest → hardest)
1. **Documentation fixes** — typo, broken link, unclear sentence in a tool's docs. (Your first PR, guaranteed merge-able, zero skill needed.)
2. **"Good first issue" labels** — most security tools tag these. Examples of repos that are famously friendly:
   - [securityonion](https://github.com/Security-Onion-Solutions/securityonion) (SOC distro)
   - [Wazuh](https://github.com/wazuh/wazuh), [Osquery](https://github.com/osquery/osquery)
   - [nmap](https://github.com/nmap/nmap), [theHarvester](https://github.com/laramies/theHarvester)
   - [DVWA](https://github.com/digininja/DVWA), [Juice Shop](https://github.com/juice-shop/juice-shop)
3. **Write a detection rule** — Sigma rules for the Sigma HQ repo; a rule for a technique not covered yet. *Extremely relevant to SOC hiring.*
4. **Improve a CTF/learning platform's content** — TryHackMe-style writeups, HTB sherlocks community answers, etc.
5. **Small feature** — a new flag in a Python security tool, a parser improvement.
6. **Security fixes in real software** — find a bug via code reading or fuzzing, fix it. (Later-tier.)

### How to actually do it
1. Pick a repo you **use** (your SIEM, your scripts' libraries)
2. Read `CONTRIBUTING.md`, set up the dev environment locally
3. Find an issue labeled `good first issue` / `help wanted`
4. Fork → branch → fix → **PR with a clear description of why, not just what**
5. Be patient and polite with maintainers; expect review rounds
6. One merged PR > ten open PRs. Quality first.

### At what level should you contribute?
| Your progress | What you can contribute |
|---|---|
| **Month 1** | Docs fixes, typo PRs. No, seriously — start now, it teaches you the Git/GitHub PR workflow you need anyway |
| **Month 2-4** | good-first-issue code fixes in Python tools, Sigma detection rules |
| **Month 4-6** | real features in small security tools, write-ups referenced in docs |
| **Month 6+** | your own security tool, security bug fixes in others' projects |

**"Comfortable" is a trap** — the workflow (docs + typos) is accessible from week 2, and by Security+ level (month 3-4) you're useful on real issues. Waiting until you "know enough" is how people wait 2 years.

---

## 11. Can I really pull it off?

Yes. Here's the evidence-based version of why, and where it can go wrong:

**Why it's yes:**
- The field genuinely hires from certifications + demonstrable skill, with or without a CS degree. SOC and helpdesk are the two most credential-and-portfolio friendly corners of IT.
- Everything you need is free or cheap: Messer, TryHackMe (~$14/mo), PortSwigger, LetsDefend, Wazuh, VirtualBox.
- You already build things (this parking system repo is proof). Most career-changers can't write a `for` loop; you're already ahead.

**The four ways people actually fail:**
1. **Tutorial hell** — infinite watching, zero doing. Antidote: for every hour of video, one hour hands-on.
2. **Cert collecting without proof-of-work** — antidote: every cert paired with a lab project on GitHub.
3. **Applying too late and too narrowly** — antidote: apply from month 2, helpdesk is not failure, NOC and MSP are also doors.
4. **Silence** — nobody gets hired invisibly. Antidote: LinkedIn posts, write-ups, Discords, local BSides/meetups. Your public trail *is* the resume in this field.

**The one-sentence version:**
> Two hours a day, Security+ by month 3, labs and write-ups public by month 4, apply to everything adjacent by month 4-5, take the foothold job at month 6, and treat that job as a 12-month bridge to the SOC — that is a plan that has worked for thousands of people exactly like you.

---

*Next steps I can help with, right in this repo: build the phishing email analyzer script, set up the Wazuh SIEM docker-compose, write the Sigma rules, or turn your Smart Parking System docs into a security-focused portfolio piece. Just ask.*
