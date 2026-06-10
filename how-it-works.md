# How TRAM Works — Technical Deep Dive

## The Problem: Why Generic Wordlists Fail CTFs

Tools like `rockyou.txt` contain millions of real-world leaked passwords. They work well in brute-force scenarios but are inefficient for CTF challenges where the password is intentionally designed around a specific fictional or provided character's identity.

CTF designers typically create passwords that:
- Are based on a character's name, pet, or backstory
- Follow common human patterns (name + year, leet substitution)
- Are complex enough to require mutation logic to find

TRAM is built for exactly this scenario.

---

## Stage 1: Base Word Extraction

Input is collected as comma-separated strings per category:

```
name:      alice
pet:       fluffy, mittens
favourite: football, liverpool
```

Each value is expanded into three case variants:

```python
["alice", "ALICE", "Alice",
 "fluffy", "FLUFFY", "Fluffy",
 "mittens", "MITTENS", "Mittens",
 "football", "FOOTBALL", "Football",
 "liverpool", "LIVERPOOL", "Liverpool"]
```

Duplicates are removed while preserving insertion order (`dict.fromkeys`).

---

## Stage 2: Single-Word Mutations

Each base word receives the following mutations:

| Mutation | Example (input: `alice`) |
|----------|--------------------------|
| Original | `alice` |
| Leet speak | `@l!c3` |
| Reversed | `ecila` |
| Symbol suffix | `alice!`, `alice@`, `alice#` |
| Number suffix | `alice0` … `alice99` |
| Year suffix | `alice1970` … `alice2025` |

**Why these patterns?** Research into leaked password databases (RockYou, LinkedIn, Adobe) consistently shows these are the most common human modifications:
- `@` for `a`, `3` for `e`, `0` for `o` — memorability hacks
- Trailing numbers and years — meeting "must include a number" requirements
- Capitalization — meeting "must include uppercase" requirements

---

## Stage 3: Multi-Word Combinations (Permutations)

All base words are combined using `itertools.permutations` up to the configured depth.

For each permutation, combinations are generated with:
- **Separators:** `""`, `_`, `-`
- **Suffixes:** `""`, `!`, `123`, `@123`, `#1`

```
alice + fluffy → alicefluffy, alice_fluffy, alice-fluffy,
                 alicefluffy!, alicefluffy123 ...
fluffy + alice → fluffyalice, fluffy_alice ...
alice + fluffy + football → aliceflubbyfootball ...
```

### Depth Warning

The number of permutations grows as `n! / (n-r)!`:

| Base words | Depth 2 | Depth 3 | Depth 4 | Depth 5 |
|-----------|---------|---------|---------|---------|
| 5         | 20      | 60      | 120     | 120     |
| 10        | 90      | 720     | 5,040   | 30,240  |
| 15        | 210     | 2,730   | 32,760  | 360,360 |

TRAM warns you if depth ≥ 4 with more than 6 base words.

---

## Stage 4: Deduplication

The final list is deduplicated using `dict.fromkeys()` which preserves order while removing exact duplicates. This matters because:
- Multiple mutations can produce the same string
- Deduplication reduces file size and cracking time

---

## Hash Auto-Detection

When cracking a hash file, TRAM infers the algorithm from digest length:

| Length | Algorithm |
|--------|-----------|
| 32 chars | MD5 |
| 40 chars | SHA-1 |
| 64 chars | SHA-256 |
| 128 chars | SHA-512 |
| Other | Try all |

This avoids requiring the user to know which algorithm was used — common in CTFs where you just find a hash file.

---

## ZIP Cracking

TRAM uses Python's built-in `zipfile` module. It calls `zf.extractall(pwd=word.encode())` and catches the `RuntimeError` / `BadZipFile` exception that ZIP raises on wrong password.

**Limitation:** This is CPU-bound Python and slower than hashcat or john. For large wordlists, export the wordlist and use `hashcat -m 17200` (PKZIP) or `john` instead.

---

## Why Not Just Use CeWL or CUPP?

| Tool | Approach |
|------|----------|
| [CeWL](https://github.com/digininja/CeWL) | Scrapes a target website for words |
| [CUPP](https://github.com/Mebus/cupp) | Interactive personal info → wordlist |
| **TRAM** | CTF-focused, cracker built-in, open architecture |

TRAM fills the same niche as CUPP but is simpler, self-contained, and has a built-in cracking loop — useful when you're racing the clock in a CTF.

---

## Extending TRAM

To add a new mutation type, add it in `generate_wordlist()`:

```python
# Example: add common password prefixes
for prefix in ['123', 'pass', 'pwd']:
    combos.append(prefix + w)
```

To add a new file type cracker, add a function `crack_<type>()` and register it in `main()`:

```python
elif ext == 'kdbx':
    crack_keepass(args.file, wordlist)
```
