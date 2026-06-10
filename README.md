# TRAM — Targeted Wordlist Generator & Cracker

```
████████╗██████╗  █████╗ ███╗   ███╗
╚══██╔══╝██╔══██╗██╔══██╗████╗ ████║
   ██║   ██████╔╝███████║██╔████╔██║
   ██║   ██╔══██╗██╔══██║██║╚██╔╝██║
   ██║   ██║  ██║██║  ██║██║ ╚═╝ ██║
   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝
```

> ⚠️ **FOR CTF AND AUTHORIZED USE ONLY.** See [disclaimer](#disclaimer) below.

**TRAM** generates a personalized wordlist from OSINT-style target information (name, birthday, pet names, favourite things) and uses it to crack ZIP archives, password hashes, and PDFs — a common pattern in CTF forensics and crypto challenges.

---

## Why it works

Most people build passwords from things they care about: their name, a pet, a year, a favourite team — combined with common patterns like `@` for `a`, or a trailing `!`. TRAM exploits this by:

1. Taking human-meaningful keywords as input
2. Applying leet-speak substitutions, case variants, and numeric suffixes
3. Generating multi-word permutations with common separators (`_`, `-`, `123`, etc.)

This is far more effective than a generic dictionary attack against targets whose background is partially known — exactly the scenario in most CTF challenges.

---

## Features

- Targeted wordlist generation from personal info
- Leet substitution (`a→@`, `e→3`, `i→!`, `o→0`, `s→$`)
- Year/number suffixes, reversed words, case variants
- Multi-word permutations up to depth 5
- Hash auto-detection by length (MD5 / SHA1 / SHA256 / SHA512)
- ZIP password cracking (pure Python, no external tools)
- Hash cracking (built-in `hashlib`)
- PDF cracking (via `john`)
- CLI flags for scripting and automation
- Wordlist export compatible with `hashcat`, `john`, `hydra`

---

## Supported File Types

| Type | Extension | Method |
|------|-----------|--------|
| ZIP  | `.zip` | Python `zipfile` |
| Hash | `.txt`, `.hash`, `.md5`, `.sha1`, `.sha256`, `.sha512` | Python `hashlib` |
| PDF  | `.pdf` | John the Ripper (`john`) |
| Other | any | Wordlist exported, manual command suggested |

---

## Installation

```bash
git clone https://github.com/KINTOKIRO/tram.git
cd tram
python tram.py --disclaimer   # read before use
```

**Requirements:** Python 3.7+, standard library only.  
Optional for PDF cracking: `sudo apt install john`

---

## Usage

### Interactive mode (guided prompts)
```bash
python tram.py -f secret.zip
```

### Wordlist generation only
```bash
python tram.py --wordlist-only -o my_wordlist.txt
```

### Control combination depth
```bash
# Default depth 3 (balanced). Depth 4-5 = very large, use with caution.
python tram.py -f hash.txt --depth 2
```

### Use with external tools
```bash
# Generate wordlist with TRAM, crack with hashcat
python tram.py --wordlist-only -o wordlist.txt
hashcat -a 0 -m 0 hash.txt wordlist.txt

# Or with john
john --wordlist=wordlist.txt hash.txt
```

### All flags
```
-f, --file          File to crack (.zip / hash .txt / .pdf)
-o, --output        Wordlist output path (default: tram_wordlist.txt)
--depth [2-5]       Max combination depth (default: 3)
--wordlist-only     Generate wordlist, skip cracking
--disclaimer        Show legal disclaimer
--no-banner         Suppress ASCII art banner
```

---

## Example

```
$ python tram.py -f ctf_challenge.zip

[*] Enter target info:

Full name: alice
Pet name(s): fluffy
Favourite things: football,liverpool

[*] Generating wordlist (depth: 3)...
[+] 18,432 words saved to tram_wordlist.txt

[*] Cracking ZIP: ctf_challenge.zip
    [ 12.4%] trying 2288/18432...
[+] PASSWORD FOUND: @l!c3fluffy!
```

---

## How the wordlist is built

```
Input: name=alice, pet=fluffy
         │
         ▼
    Base words: alice, ALICE, Alice, fluffy, FLUFFY, Fluffy
         │
         ▼
    Single mutations:
      alice → @l!c3 (leet), ecila (reversed)
      alice0..alice99, alice1970..alice2025
         │
         ▼
    Combos (depth 3):
      alice+fluffy, fluffy+alice
      alice_fluffy, alice-fluffy
      alicefluffy!, alicefluffy123
      ...
```

---

## Project Structure

```
tram/
├── tram.py              Main tool
├── README.md            This file
├── LICENSE              MIT License
├── requirements.txt     Dependencies (stdlib only)
├── .gitignore
├── examples/
│   ├── sample_hash.txt  Example MD5 hash for testing
│   └── test_zip.zip     Password-protected ZIP for testing
└── docs/
    └── how-it-works.md  Deep dive into wordlist generation logic
```

---

## Disclaimer

This tool is provided for **educational purposes, CTF competitions, and authorized security testing only**.

- Do NOT use this against systems, files, or accounts you do not own
- Do NOT use this without explicit written permission from the target owner
- The author is not responsible for any misuse or damage caused by this tool

Unauthorized use may violate the Computer Fraud and Abuse Act (CFAA), the Computer Misuse Act, or equivalent laws in your jurisdiction.

---

## Author

**KINTOKIRO** — CTF player & security researcher

---

## License

MIT License — see [LICENSE](LICENSE) for details.
