#!/usr/bin/env python3
"""
TRAM - Targeted wordlist generator and cracker for CTF use.
Author: KINTOKIRO
License: MIT (see LICENSE)
"""

import argparse
import hashlib
import itertools
import os
import sys
import zipfile
import subprocess

LOGO = """
\033[1;32m
████████╗██████╗  █████╗ ███╗   ███╗
╚══██╔══╝██╔══██╗██╔══██╗████╗ ████║
   ██║   ██████╔╝███████║██╔████╔██║
   ██║   ██╔══██╗██╔══██║██║╚██╔╝██║
   ██║   ██║  ██║██║  ██║██║ ╚═╝ ██║
   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝
\033[0m
\033[1;37m        Created by: KINTOKIRO\033[0m
\033[0;90m        Targeted wordlist generator & cracker\033[0m
\033[0;90m        --------------------------------\033[0m
\033[1;31m        FOR CTF AND AUTHORIZED USE ONLY\033[0m
\033[0;90m        --------------------------------\033[0m
"""

DISCLAIMER = """
\033[1;33m[!] LEGAL DISCLAIMER\033[0m
This tool is intended ONLY for:
  - Capture The Flag (CTF) competitions
  - Authorized penetration testing
  - Password recovery on files you own

Unauthorized use against systems or files you do not own or have
explicit permission to test is illegal and unethical.
By using this tool, you accept full responsibility for your actions.
"""

MAX_BASE_WORDS_WARNING = 6


# ---------------------------------------------------------------------------
# Mutations
# ---------------------------------------------------------------------------

def leet(word):
    return (word
            .replace('a', '@')
            .replace('e', '3')
            .replace('i', '!')
            .replace('o', '0')
            .replace('s', '$'))


def generate_wordlist(info, max_combo=3):
    """
    Build a targeted wordlist from personal info.
    max_combo controls the maximum permutation depth (2-5).
    Higher values produce exponentially more words and RAM usage.
    """
    base = []
    for val in info.values():
        if not val:
            continue
        for word in [v.strip() for v in val.split(',') if v.strip()]:
            base.extend([word.lower(), word.upper(), word.capitalize()])

    base = list(dict.fromkeys(base))

    if len(base) > MAX_BASE_WORDS_WARNING and max_combo >= 4:
        print(f'\033[1;33m[!] {len(base)} base words with combo depth {max_combo} '
              f'may generate millions of entries and use significant memory.\033[0m')
        confirm = input('    Continue? [y/N]: ').strip().lower()
        if confirm != 'y':
            print('\033[1;31m[-] Aborted.\033[0m')
            sys.exit(0)

    combos = []

    for w in base:
        combos.append(w)
        combos.append(leet(w))
        combos.append(w[::-1])
        combos.append(w + '!')
        combos.append(w + '@')
        combos.append(w + '#')
        for num in range(0, 100):
            combos.append(w + str(num))
        for year in range(1970, 2026):
            combos.append(w + str(year))

    separators = ['', '_', '-']
    suffixes = ['', '!', '123', '@123', '#1']

    for n in range(2, min(max_combo, len(base)) + 1):
        for perm in itertools.permutations(base, n):
            for sep in separators:
                combined = sep.join(perm)
                for suf in suffixes:
                    combos.append(combined + suf)

    return list(dict.fromkeys(combos))


# ---------------------------------------------------------------------------
# Crackers
# ---------------------------------------------------------------------------

def crack_zip(filepath, wordlist):
    print(f'\n\033[1;36m[*] Cracking ZIP:\033[0m {filepath}')
    total = len(wordlist)
    try:
        with zipfile.ZipFile(filepath) as zf:
            for i, word in enumerate(wordlist):
                if i % 500 == 0:
                    pct = (i / total) * 100
                    print(f'    [{pct:5.1f}%] trying {i}/{total}...', end='\r')
                try:
                    zf.extractall(pwd=word.encode())
                    print(f'\n\033[1;32m[+] PASSWORD FOUND: {word}\033[0m')
                    return word
                except Exception:
                    continue
    except zipfile.BadZipFile:
        print('\033[1;31m[-] Not a valid ZIP file.\033[0m')
    print('\n\033[1;31m[-] Password not found in wordlist.\033[0m')
    return None


def crack_hash(filepath, wordlist):
    print(f'\n\033[1;36m[*] Cracking hash:\033[0m {filepath}')
    with open(filepath) as f:
        hash_val = f.read().strip().lower()

    algo_map = {32: ['md5'], 40: ['sha1'], 64: ['sha256'], 128: ['sha512']}
    candidates = algo_map.get(len(hash_val), ['md5', 'sha1', 'sha256', 'sha512'])
    print(f'    hash : {hash_val}')
    print(f'    algos: {", ".join(candidates)}')

    total = len(wordlist)
    for i, word in enumerate(wordlist):
        if i % 500 == 0:
            pct = (i / total) * 100
            print(f'    [{pct:5.1f}%] trying {i}/{total}...', end='\r')
        for algo in candidates:
            h = hashlib.new(algo)
            h.update(word.encode())
            if h.hexdigest() == hash_val:
                print(f'\n\033[1;32m[+] PASSWORD FOUND: {word}  (algo: {algo})\033[0m')
                return word

    print('\n\033[1;31m[-] Password not found in wordlist.\033[0m')
    return None


def crack_pdf(filepath, wordlist_file):
    print(f'\n\033[1;36m[*] Cracking PDF:\033[0m {filepath}')
    print('\033[0;90m    Tip: run `pdf2john <file> > hash.txt` first for better results.\033[0m')
    try:
        result = subprocess.run(
            ['john', '--wordlist=' + wordlist_file, filepath],
            capture_output=True, text=True
        )
        print(result.stdout)
        if 'No password hashes loaded' in result.stdout:
            print('\033[1;33m[!] Could not load PDF hashes directly.\033[0m')
            print('    Try: pdf2john ' + filepath + ' > hash.txt')
            print('    Then run TRAM against hash.txt instead.')
    except FileNotFoundError:
        print('\033[1;31m[-] john not found. Install: sudo apt install john\033[0m')


# ---------------------------------------------------------------------------
# Interactive input
# ---------------------------------------------------------------------------

def interactive_info():
    print()
    print('\033[1;33m[*] Enter target info to build wordlist (press Enter to skip optional):\033[0m')
    print()

    def get(prompt, optional=False):
        val = input(prompt).strip()
        return val if val else None

    return {
        'name':      get('\033[1;37mFull name: \033[0m'),
        'nickname':  get('\033[1;37mNickname (optional): \033[0m', optional=True),
        'birthday':  get('\033[1;37mBirthday e.g. 01011990 (optional): \033[0m', optional=True),
        'pet':       get('\033[1;37mPet name(s), comma separated (optional): \033[0m', optional=True),
        'favourite': get('\033[1;37mFavourites, comma separated e.g. pizza,football (optional): \033[0m', optional=True),
        'partner':   get('\033[1;37mPartner/family name (optional): \033[0m', optional=True),
        'keywords':  get('\033[1;37mOther keywords (optional): \033[0m', optional=True),
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser():
    p = argparse.ArgumentParser(
        prog='tram',
        description='TRAM — Targeted wordlist generator & cracker (CTF use only)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            'Examples:\n'
            '  python tram.py -f secret.zip\n'
            '  python tram.py -f hash.txt --depth 2\n'
            '  python tram.py --wordlist-only -o mywords.txt\n'
            '  python tram.py --disclaimer'
        )
    )
    p.add_argument('-f', '--file',        help='File to crack (.zip / .txt hash / .pdf)')
    p.add_argument('-o', '--output',      default='tram_wordlist.txt',
                                          help='Wordlist output path (default: tram_wordlist.txt)')
    p.add_argument('--depth',             type=int, default=3, choices=[2, 3, 4, 5],
                                          help='Max word combination depth (default: 3)')
    p.add_argument('--wordlist-only',     action='store_true',
                                          help='Generate wordlist only, skip cracking')
    p.add_argument('--disclaimer',        action='store_true',
                                          help='Show legal disclaimer and exit')
    p.add_argument('--no-banner',         action='store_true',
                                          help='Suppress ASCII banner')
    return p


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.disclaimer:
        print(DISCLAIMER)
        sys.exit(0)

    if not args.no_banner:
        print(LOGO)

    if args.file and not os.path.exists(args.file):
        print(f'\033[1;31m[-] File not found: {args.file}\033[0m')
        sys.exit(1)

    info = interactive_info()

    print()
    print(f'\033[1;33m[*] Generating wordlist (combo depth: {args.depth})...\033[0m')
    wordlist = generate_wordlist(info, max_combo=args.depth)

    with open(args.output, 'w') as f:
        f.write('\n'.join(wordlist))
    print(f'\033[1;32m[+] {len(wordlist):,} words saved to {args.output}\033[0m')

    if args.wordlist_only or not args.file:
        print('\033[0;90m    Compatible with: hashcat, john, hydra, and most password crackers\033[0m')
        sys.exit(0)

    ext = args.file.rsplit('.', 1)[-1].lower()
    print(f'\033[1;32m[+] Detected file type: {ext.upper()}\033[0m')

    if ext == 'zip':
        crack_zip(args.file, wordlist)
    elif ext in ('hash', 'txt', 'md5', 'sha1', 'sha256', 'sha512'):
        crack_hash(args.file, wordlist)
    elif ext == 'pdf':
        crack_pdf(args.file, args.output)
    else:
        print(f'\033[1;33m[!] File type .{ext} not directly supported.\033[0m')
        print(f'    Wordlist saved to {args.output}')
        print(f'    Try manually:')
        print(f'      hashcat -a 0 -m 0 {args.file} {args.output}')
        print(f'      john --wordlist={args.output} {args.file}')


if __name__ == '__main__':
    main()
