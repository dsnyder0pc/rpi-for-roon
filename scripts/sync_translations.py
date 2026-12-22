#!/usr/bin/env python3
"""
sync_translations.py

A tool to keep translation files in sync with the master English 'Diretta.md' document.
It tracks changes (insertions, deletions, modifications) from 'git diff',
applies structural updates to the translation files, generates translation TODOs,
and applies translated entries back while verifying formatting.

Workflow:
  1. Modify 'Diretta.md' as needed.
  2. Run 'python3 scripts/sync_translations.py' (or 'sync_translations.py --ref HEAD')
     This structurally aligns the translation files and generates 'translations/todo_<lang>.json' files.
  3. Translate the entries in the 'todo_<lang>.json' files.
  4. Run 'python3 scripts/sync_translations.py --apply'
     This applies the translated strings, aligns indentation, verifies correctness, and cleans up.

Every command is safe to re-run. Before patching a translation, --sync classifies it
against both the old and the new Diretta.md: a file already aligned with the new
source is left untouched and only its TODO list is refreshed, so running --sync twice
(or running it after translations were updated by hand) cannot double-apply a hunk.
A file matching neither source is reported and skipped rather than patched blindly.

The one exception to "safe to re-run" is a line whose English was rewritten in
place. Such a line is reported until its TODO entry is cleared, because a
re-translated line and a stale one are indistinguishable without reading the
language. Repetition is the safe failure here: --apply never writes an
untranslated entry over an existing translation, so the cost is a reminder that
outstays its welcome rather than a regression that goes unnoticed.

Links between sections are checked too, in English and in every translation.
A translated heading has a translated anchor, so --apply points links at it, and
--verify fails on any link that reaches no heading or a different section from
the English one. After renaming headings, --fix-links repairs what it can.

--verify also reports terminology drift on lines that changed against --ref: a
term the rest of that translation borrows verbatim from the English, which the
changed line renders some other way instead. That is advisory and never changes
the exit status, because whether a substitution is wrong is a question about
language rather than about structure. It is scoped to the diff on purpose --
over a whole file it finds dozens of lines per language, and a check that always
complains is a check nobody reads. On a clean tree it says nothing.

Exit status is non-zero if any file could not be synced, applied, or verified.
"""

import os
import re
import sys
import json
import argparse
import subprocess
import unicodedata
from urllib.parse import unquote

# Resolve repository root so the script can be run from any directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
os.chdir(REPO_ROOT)

SRC_PATH = "Diretta.md"
TRANSLATIONS_DIR = "translations"

def get_languages():
    """Auto-detect target languages based on existing Diretta-*.md files."""
    languages = []
    if not os.path.isdir(TRANSLATIONS_DIR):
        return languages
    for name in os.listdir(TRANSLATIONS_DIR):
        if name.startswith("Diretta-") and name.endswith(".md"):
            lang = name[len("Diretta-"):-3]
            if lang not in ["new", "draft", "de-new", "fr-new", "ja-new", "it-new"]:
                languages.append(lang)
    return sorted(languages)

def run_git_diff(ref):
    """Run git diff on Diretta.md against a specific revision/ref."""
    cmd = ["git", "diff", "-U0", ref, SRC_PATH]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
    if res.returncode != 0:
        print(f"Error running git diff: {res.stderr.strip()}")
        sys.exit(1)
    return res.stdout

def read_src_at_ref(ref):
    """Return the contents of Diretta.md as it existed at a git ref, as a list of lines."""
    cmd = ["git", "show", f"{ref}:{SRC_PATH}"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
    if res.returncode != 0:
        print(f"Error reading {SRC_PATH} at '{ref}': {res.stderr.strip()}")
        sys.exit(1)
    return res.stdout.splitlines()

def is_aligned_with(target_lines, src_lines):
    """True if target_lines is a structurally valid translation of src_lines.

    This is the invariant the tool maintains: same line count, same code/indent
    structure, with only translatable text allowed to differ.
    """
    return verify_translation(src_lines, target_lines, quiet=True)

def hunk_placeholders(hunks):
    """Map 1-based line numbers in the NEW source to the English text added there.

    Derived purely from the diff metadata, so it is valid regardless of whether a
    given translation has already been synced.
    """
    placeholders = {}
    for hunk in hunks:
        for offset, added_line in enumerate(hunk['added_lines']):
            placeholders[hunk['new_start'] + offset] = added_line
    return placeholders

def rewritten_lines(hunks):
    """Line numbers in the NEW source whose English was rewritten in place.

    Only hunks that replace lines one for one qualify: there the Nth added line
    is unambiguously the new text for the Nth removed line. A hunk that changes
    the line count is handled by the structural patch instead, which already
    leaves an English placeholder behind for translation.
    """
    rewritten = set()
    for hunk in hunks:
        added, removed = hunk['added_lines'], hunk['removed_lines']
        if not removed or len(added) != len(removed):
            continue
        for offset in range(len(added)):
            rewritten.add(hunk['new_start'] + offset)
    return rewritten


def build_todo(placeholders, rewritten, needs_translation, target_lines):
    """Collect lines that still need translating.

    Two kinds qualify, and only the first is visible to a content comparison.
    A line still holding English is an untranslated placeholder, whether it was
    just inserted or never got done. A line whose English was rewritten in
    place is stale even though it reads as a perfectly good translation -- it
    translates a sentence that no longer exists -- and nothing about the line
    itself reveals that, which is why the diff's removed lines are needed.

    The second kind cannot be detected as *done* either: a re-translated line
    is indistinguishable from a stale one without knowing the language. So a
    rewritten line keeps being listed until its TODO entry is removed. That is
    deliberate -- a stale translation reported twice costs a moment, and one
    reported never is a silent regression. `apply_todo_to_lines` is what makes
    the repetition safe, by refusing to write English over a real translation.
    """
    todo = {}
    for line_num, english_text in sorted(placeholders.items()):
        if not needs_translation.get(line_num, False):
            continue
        idx = line_num - 1
        if idx >= len(target_lines):
            continue
        if target_lines[idx].strip() == english_text.strip() or line_num in rewritten:
            todo[str(line_num)] = english_text
    return todo


def apply_todo_to_lines(todo, src_lines, target_lines):
    """Write translated lines into target_lines, refusing the unsafe ones.

    A TODO value identical to the English source is an entry nobody translated.
    Writing it where the target still holds the English placeholder is a no-op,
    but writing it over a real translation would replace that language's text
    with English -- so those entries are skipped and reported instead of
    applied. This is what lets a rewritten line be listed repeatedly without
    ever costing the reader their translation.

    Returns:
        list: 1-based line numbers skipped because they were still English.
    """
    skipped = []
    for line_num_str, translation in todo.items():
        idx = int(line_num_str) - 1
        src_line = src_lines[idx]
        if translation.strip() == src_line.strip() \
                and target_lines[idx].strip() != src_line.strip():
            skipped.append(int(line_num_str))
            continue
        # Align leading space exactly
        src_space = len(src_line) - len(src_line.lstrip())
        target_lines[idx] = ' ' * src_space + translation.lstrip()
    return skipped

def parse_diff(diff_output):
    """Parse unified diff hunks into structured metadata."""
    hunks = []
    current_hunk = None
    header_pattern = re.compile(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@')
    
    for line in diff_output.splitlines():
        if line.startswith("@@"):
            m = header_pattern.match(line)
            if m:
                if current_hunk:
                    hunks.append(current_hunk)
                
                old_start = int(m.group(1))
                old_len = int(m.group(2)) if m.group(2) is not None else 1
                new_start = int(m.group(3))
                new_len = int(m.group(4)) if m.group(4) is not None else 1
                
                current_hunk = {
                    'old_start': old_start,
                    'old_len': old_len,
                    'new_start': new_start,
                    'new_len': new_len,
                    'added_lines': [],
                    'removed_lines': []
                }
        elif current_hunk is not None:
            if line.startswith("+"):
                current_hunk['added_lines'].append(line[1:])
            elif line.startswith("-"):
                current_hunk['removed_lines'].append(line[1:])
            
    if current_hunk:
        hunks.append(current_hunk)
        
    return hunks

def analyze_lines(lines):
    """Determine which lines in the new Diretta.md need translation/review."""
    needs_translation = {}
    in_code_block = False
    
    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            needs_translation[line_num] = False
            continue
        
        if in_code_block:
            is_translatable = False
            if "#" in line:
                is_translatable = True
            elif "echo " in line:
                m = re.search(r'echo\s+("[^"]+"|\'[^\']+\')', line)
                if m:
                    content = m.group(1).strip("\"'")
                    if re.search(r'[a-zA-Z]{2,}\s+[a-zA-Z]{2,}', content):
                        is_translatable = True
            elif "read " in line and (" -p" in line or " -rp" in line):
                m = re.search(r'read\s+(-\S+\s+)?("[^"]+"|\'[^\']+\')', line)
                if m:
                    content = m.group(2).strip("\"'")
                    if re.search(r'[a-zA-Z]{2,}\s+[a-zA-Z]{2,}', content):
                        is_translatable = True
            elif "PS3=" in line:
                m = re.search(r'PS3\s*=\s*("[^"]+"|\'[^\']+\')', line)
                if m:
                    content = m.group(1).strip("\"'")
                    if re.search(r'[a-zA-Z]{2,}\s+[a-zA-Z]{2,}', content):
                        is_translatable = True
            needs_translation[line_num] = is_translatable
        else:
            # Outside a code block, empty lines are skipped; others need translation
            if stripped == "":
                needs_translation[line_num] = False
            else:
                needs_translation[line_num] = True
                
    return needs_translation

def apply_hunks_to_lines(lines, hunks):
    """Apply diff hunks in reverse order (bottom-to-top) to avoid index shifting."""
    new_lines = list(lines)
    inserted_placeholders = {}
    
    sorted_hunks = sorted(hunks, key=lambda h: h['old_start'], reverse=True)
    
    for hunk in sorted_hunks:
        old_start = hunk['old_start']
        old_len = hunk['old_len']
        new_start = hunk['new_start']
        new_len = hunk['new_len']
        added_lines = hunk['added_lines']
        
        if old_len > 0:
            start_idx = old_start - 1
            end_idx = start_idx + old_len
        else:
            start_idx = old_start
            end_idx = old_start
            
        new_lines[start_idx:end_idx] = added_lines
        
        # Track 1-based line numbers in the final file structure
        for idx_offset, added_line in enumerate(added_lines):
            final_line_num = new_start + idx_offset
            inserted_placeholders[final_line_num] = added_line
            
    return new_lines, inserted_placeholders

def check_variables_match(src, dst):
    """Verify that any shell variables or subshells inside the line are preserved exactly."""
    vars_src = re.findall(r'(\$\([^)]+\)|\$\{[^}]+\}|\$[a-zA-Z_][a-zA-Z0-9_]*)', src)
    vars_dst = re.findall(r'(\$\([^)]+\)|\$\{[^}]+\}|\$[a-zA-Z_][a-zA-Z0-9_]*)', dst)
    return vars_src == vars_dst

def verify_echo_match(src, dst):
    """Check if the echo commands are structurally identical, allowing only string arguments to differ."""
    if not check_variables_match(src, dst):
        return False
    # Normalize double-quoted and single-quoted strings that do not contain nested quotes, allowing optional flags like -e or -n
    src_norm = re.sub(r'echo\s+((?:-\S+\s+)*)("[^"]*"|\'[^\']*\')', r'echo \1<STR>', src)
    dst_norm = re.sub(r'echo\s+((?:-\S+\s+)*)("[^"]*"|\'[^\']*\')', r'echo \1<STR>', dst)
    # Perform a second pass for nested contexts (e.g. inside aliases)
    src_norm = re.sub(r'echo\s+((?:-\S+\s+)*)("[^"]*"|\'[^\']*\')', r'echo \1<STR>', src_norm)
    dst_norm = re.sub(r'echo\s+((?:-\S+\s+)*)("[^"]*"|\'[^\']*\')', r'echo \1<STR>', dst_norm)
    return src_norm.strip() == dst_norm.strip()

def verify_read_match(src, dst):
    """Check if the read commands are structurally identical, allowing only the prompt string to differ."""
    if not check_variables_match(src, dst):
        return False
    src_norm = re.sub(r'read\s+(-\S+\s+)?("[^"]*"|\'[^\']*\')', r'read \1<STR>', src)
    dst_norm = re.sub(r'read\s+(-\S+\s+)?("[^"]*"|\'[^\']*\')', r'read \1<STR>', dst)
    return src_norm.strip() == dst_norm.strip()

def verify_ps3_match(src, dst):
    """Check if the PS3 prompt assignment is structurally identical, allowing only the prompt string to differ."""
    if not check_variables_match(src, dst):
        return False
    src_norm = re.sub(r'PS3\s*=\s*("[^"]*"|\'[^\']*\')', 'PS3=<STR>', src)
    dst_norm = re.sub(r'PS3\s*=\s*("[^"]*"|\'[^\']*\')', 'PS3=<STR>', dst)
    return src_norm.strip() == dst_norm.strip()

def verify_codeblock_line(src, dst):
    """Verify code block lines, allowing translated comments, echo strings, read prompts, and PS3 prompts."""
    if src.strip() == dst.strip():
        return True
        
    # Check for inline comments
    src_parts = src.split("#", 1)
    dst_parts = dst.split("#", 1)
    if len(src_parts) == 2 and len(dst_parts) == 2:
        cmd_src, cmd_dst = src_parts[0], dst_parts[0]
        if cmd_src.strip() == cmd_dst.strip():
            return True
        if "echo " in cmd_src and "echo " in cmd_dst:
            return verify_echo_match(cmd_src, cmd_dst)
        if "read " in cmd_src and "read " in cmd_dst:
            if ("-p" in cmd_src and "-p" in cmd_dst) or ("-rp" in cmd_src and "-rp" in cmd_dst):
                return verify_read_match(cmd_src, cmd_dst)
        if "PS3=" in cmd_src and "PS3=" in cmd_dst:
            return verify_ps3_match(cmd_src, cmd_dst)
            
    # Check for simple echo statements
    if "echo " in src and "echo " in dst:
        return verify_echo_match(src, dst)
        
    # Check for simple read prompts
    if "read " in src and "read " in dst:
        if ("-p" in src and "-p" in dst) or ("-rp" in src and "-rp" in dst):
            return verify_read_match(src, dst)
            
    # Check for simple PS3 prompts
    if "PS3=" in src and "PS3=" in dst:
        return verify_ps3_match(src, dst)
        
    return False

def verify_translation(src_lines, dst_lines, quiet=False):
    """Verify that a translation file matches the source file's format, code blocks, and indentation."""
    def report(msg):
        if not quiet:
            print(msg)

    if len(src_lines) != len(dst_lines):
        report(f"  [Error] Line count mismatch: Source={len(src_lines)}, Target={len(dst_lines)}")
        return False
        
    errors = 0
    in_code_block = False
    is_bash_block = True
    
    for i in range(len(src_lines)):
        src = src_lines[i]
        dst = dst_lines[i]
        
        if (src == '') != (dst == ''):
            report(f"  [Error] Line {i+1}: Empty line mismatch.")
            errors += 1
            if errors > 5: break
            
        if src.strip().startswith("```"):
            if not dst.strip().startswith("```") or src.strip() != dst.strip():
                report(f"  [Error] Line {i+1}: Code block tag mismatch. SRC={repr(src)}, DST={repr(dst)}")
                errors += 1
                if errors > 5: break
            if not in_code_block:
                in_code_block = True
                tag = src.strip()[3:].strip().lower()
                is_bash_block = ("bash" in tag) or ("sh" in tag) or (tag == "")
            else:
                in_code_block = False
                
        elif in_code_block:
            if is_bash_block:
                is_src_comment = src.strip().startswith("#")
                is_dst_comment = dst.strip().startswith("#")
                if is_src_comment != is_dst_comment:
                    report(f"  [Error] Line {i+1}: Code block comment status mismatch.")
                    errors += 1
                    if errors > 5: break
                    
                if not is_src_comment:
                    if not verify_codeblock_line(src, dst):
                        report(f"  [Error] Line {i+1}: Code block command mismatch. SRC={repr(src)}, DST={repr(dst)}")
                        errors += 1
                        if errors > 5: break
                        
        src_space = len(src) - len(src.lstrip())
        dst_space = len(dst) - len(dst.lstrip())
        if src_space != dst_space:
            report(f"  [Error] Line {i+1}: Indentation mismatch. SRC={repr(src)}, DST={repr(dst)}")
            errors += 1
            if errors > 5: break
            
    return errors == 0

# --- Internal links ----------------------------------------------------------
#
# GitHub builds a heading's anchor from its text, so translating a heading
# changes the anchor and every link still using the English one goes nowhere.
# Nothing shows it: the text around the link reads fine. Line alignment settles
# it without guesswork, because a link must land on the same line number the
# English link does. That also catches a link to a heading which exists but is
# the wrong one.
#
# A guide may also link to itself by full URL. Those are held to the same rule,
# and must name the file they are in.
BLOB_URL = "https://github.com/dsnyder0pc/rpi-for-roon/blob/main/"
LINK_RE = re.compile(
    r"\]\((" + re.escape(BLOB_URL) + r"(?:translations/)?Diretta(?:-\w+)?\.md)?#([^)\s]+)\)")
QUOTE_RE = re.compile(r"^(?:\s{0,3}>\s?)+")


def outside_fences(lines):
    """Yield (0-based line, text) outside code blocks, with quote markers removed."""
    fenced = False
    for index, line in enumerate(lines):
        text = QUOTE_RE.sub("", line)
        if text.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            yield index, text


def slugify(heading):
    """The anchor GitHub gives a heading."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading.strip())
    text = re.sub(r"[`*]", "", text).lower()
    # Combining marks are kept, which \w alone would drop: the one inside a
    # warning-sign emoji ends up in GitHub's anchor though the sign does not.
    kept = (c for c in text if re.match(r"[\w\- ]", c) or unicodedata.category(c)[0] == "M")
    return "".join(kept).replace(" ", "-")


def heading_anchors(lines):
    """Map each heading's anchor to its 0-based line, numbering repeats as GitHub does."""
    anchors, seen = {}, {}
    for index, line in outside_fences(lines):
        match = re.match(r" {0,3}#{1,6}\s+(.*?)(?:\s+#+)?\s*$", line)
        if match:
            slug = slugify(match.group(1))
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            anchors[f"{slug}-{count}" if count else slug] = index
    return anchors


def internal_links(lines, path):
    """Map 0-based line numbers to the anchors linked from that line.

    A full URL naming a different file than `path` is returned whole, so that it
    matches no heading and is reported.
    """
    links = {}
    for index, line in outside_fences(lines):
        found = [unquote(m.group(2)) if m.group(1) in (None, BLOB_URL + path)
                 else f"{m.group(1)}#{m.group(2)}" for m in LINK_RE.finditer(line)]
        if found:
            links[index] = found
    return links


def localize_links(src_lines, target_lines, target_path):
    """Point links that still use an English anchor at the translated heading.

    Edits target_lines in place and returns how many links changed. A line with
    one link takes its section from the English line. With several the order may
    differ, so there only a dead anchor known in English is rewritten, and
    --verify reports whatever is left.
    """
    src_links = internal_links(src_lines, SRC_PATH)
    src_anchors, own = heading_anchors(src_lines), heading_anchors(target_lines)
    by_line = {index: slug for slug, index in own.items()}
    changed = 0

    def fix(match):
        nonlocal changed
        url, anchor = match.group(1), unquote(match.group(2))
        source = src_links.get(index, [])
        if len(source) == 1 and len(found) == 1:
            slug = by_line.get(src_anchors.get(source[0]))
        else:
            slug = anchor if anchor in own else by_line.get(src_anchors.get(anchor))
        here = url and BLOB_URL + target_path
        if slug is None or (slug, here) == (anchor, url):
            return match.group(0)
        changed += 1
        return f"]({here or ''}#{slug})"

    for index, found in internal_links(target_lines, target_path).items():
        target_lines[index] = LINK_RE.sub(fix, target_lines[index])
    return changed


def check_links(src_lines, target_lines=None, target_path=SRC_PATH):
    """Return (0-based line, message) for each bad internal link.

    With no target_lines, checks the English file against its own headings.
    """
    lines = src_lines if target_lines is None else target_lines
    own, problems = heading_anchors(lines), []
    links = internal_links(lines, target_path)
    for index, found in links.items():
        problems += [(index, f"link to '{a}' matches no heading in this file") for a in found if a not in own]
    if target_lines is None:
        return problems

    src_anchors, src_links = heading_anchors(src_lines), internal_links(src_lines, SRC_PATH)
    for index in sorted(set(links) | set(src_links)):
        found = links.get(index, [])
        if any(a not in own for a in found):
            continue  # already reported
        # Sorted, because a translation may name two sections in another order.
        want = sorted(src_anchors.get(a, -1) for a in src_links.get(index, []))
        if sorted(own[a] for a in found) != want:
            problems.append((index, "links do not go to the same sections as the English line"))
    return problems


def report_links(src_lines, target_lines=None, target_path=SRC_PATH):
    """Print bad internal links and return how many there are."""
    problems = check_links(src_lines, target_lines, target_path)
    for index, message in problems:
        print(f"  [Error] Line {index + 1}: {message}.")
    return len(problems)


def cmd_sync(ref, dry_run=False):
    """Extract changes in Diretta.md and structurally sync translation files.

    Safe to re-run: each translation file is classified before it is touched, so a
    file that is already aligned with the new Diretta.md is never patched a second
    time. Re-running only refreshes the TODO lists.
    """
    if not os.path.exists(SRC_PATH):
        print(f"Source file {SRC_PATH} not found.")
        sys.exit(1)

    diff_output = run_git_diff(ref)
    if not diff_output.strip():
        print(f"No changes detected in {SRC_PATH} compared to reference '{ref}'.")
        return 0

    hunks = parse_diff(diff_output)
    print(f"Parsed {len(hunks)} diff hunks from git diff.")

    old_src_lines = read_src_at_ref(ref)
    with open(SRC_PATH, 'r', encoding='utf-8') as f:
        new_src_lines = f.read().splitlines()

    needs_translation = analyze_lines(new_src_lines)
    placeholders = hunk_placeholders(hunks)
    # Lines whose English was replaced in place. Their translations are stale
    # but structurally valid, so nothing else in this tool can spot them.
    rewritten = rewritten_lines(hunks)
    languages = get_languages()

    if not languages:
        print("No translation files found in translations/ directory.")
        return 0

    print(f"Syncing target languages: {', '.join(languages)}")
    if dry_run:
        print("(dry run: no files will be modified)")

    errors = 0

    for lang in languages:
        target_path = os.path.join(TRANSLATIONS_DIR, f"Diretta-{lang}.md")
        todo_path = os.path.join(TRANSLATIONS_DIR, f"todo_{lang}.json")

        with open(target_path, 'r', encoding='utf-8') as f:
            target_lines = f.read().splitlines()

        # Classify before touching anything. Check the new source first so that an
        # already-synced file is never patched again (the ambiguous case, where a
        # change only affects translatable text, resolves to "leave it alone").
        if is_aligned_with(target_lines, new_src_lines):
            new_target_lines = target_lines
            status = "already in sync"
        elif is_aligned_with(target_lines, old_src_lines):
            new_target_lines, _ = apply_hunks_to_lines(target_lines, hunks)
            if len(new_target_lines) != len(new_src_lines):
                print(f"  - [{lang}] [Error] Patch produced {len(new_target_lines)} lines, "
                      f"expected {len(new_src_lines)}. {target_path} left unchanged.")
                errors += 1
                continue
            status = "structurally updated"
        else:
            print(f"  - [{lang}] [Error] {target_path} matches neither the old nor the new "
                  f"{SRC_PATH}; it may have drifted. Run --verify for details. Left unchanged.")
            errors += 1
            continue

        todo = build_todo(placeholders, rewritten, needs_translation, new_target_lines)
        stale = sum(1 for line_num in todo if int(line_num) in rewritten)

        if dry_run:
            print(f"  - [{lang}] {status}; would leave {len(todo)} line(s) to translate.")
            continue

        if status == "structurally updated":
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write("\n".join(new_target_lines) + "\n")

        if todo:
            with open(todo_path, 'w', encoding='utf-8') as f:
                json.dump(todo, f, indent=2, ensure_ascii=False)
            detail = f"{len(todo)} items"
            if stale:
                detail += f", {stale} rewritten in English and now stale"
            print(f"  - [{lang}] {target_path} {status}. TODO file: {todo_path} ({detail}).")
        else:
            if os.path.exists(todo_path):
                os.remove(todo_path)
            print(f"  - [{lang}] {target_path} {status}. No lines require translation.")

    return 1 if errors else 0

def cmd_apply():
    """Apply translations from todo_*.json files, format indentation, verify correctness, and clean up."""
    languages = get_languages()
    
    # Read source lines for verification
    with open(SRC_PATH, 'r', encoding='utf-8') as f:
        src_lines = f.read().splitlines()
        
    applied_count = 0
    failures = 0

    for lang in languages:
        todo_path = os.path.join(TRANSLATIONS_DIR, f"todo_{lang}.json")
        target_path = os.path.join(TRANSLATIONS_DIR, f"Diretta-{lang}.md")
        
        if not os.path.exists(todo_path):
            continue
            
        print(f"Applying translations for [{lang}]...")
        with open(todo_path, 'r', encoding='utf-8') as f:
            todo = json.load(f)
            
        with open(target_path, 'r', encoding='utf-8') as f:
            target_lines = f.read().splitlines()
            
        # Check if the length is already correct
        if len(target_lines) != len(src_lines):
            print(f"  [Error] Cannot apply translations. Target file length ({len(target_lines)}) does not match source file length ({len(src_lines)}). Did you forget to run sync first?")
            failures += 1
            continue
            
        # Apply translations and enforce indentation
        skipped = apply_todo_to_lines(todo, src_lines, target_lines)

        fixed = localize_links(src_lines, target_lines, target_path)
        if fixed:
            print(f"  Pointed {fixed} link(s) at this translation's own headings.")

        # Verify correctness
        if verify_translation(src_lines, target_lines) and not report_links(src_lines, target_lines, target_path):
            # Save the file
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write("\n".join(target_lines) + "\n")
            if skipped:
                # Written, but not finished: these lines still read in English
                # in the TODO, so the file keeps its existing translation and
                # the TODO stays as the reminder.
                print(f"  [Warning] {target_path} updated, but line(s) "
                      f"{', '.join(str(n) for n in skipped)} were left alone: their "
                      f"{todo_path} entries are still English and would have replaced "
                      f"a real translation. Translate them or delete the entries.")
                failures += 1
                continue
            print(f"  [Success] Verification passed for {target_path}. Cleaning up {todo_path}.")
            os.remove(todo_path)
            applied_count += 1
        else:
            print(f"  [Warning] Verification failed for {target_path}. Please check formatting errors above. {todo_path} was not deleted.")
            failures += 1

    if applied_count == 0:
        print("No translations were applied. (Are there any todo_*.json files present?)")

    return 1 if failures else 0

# --- Terminology drift -------------------------------------------------------
#
# A translation can be structurally perfect and still say the wrong thing. The
# paragraph that prompted this check rendered "bootloader" as "gestor de
# arranque" in Spanish and the board as "Platine" in German, where those files
# say "bootloader" and "Board" everywhere else -- including in the very section
# the new text points at. Nothing above catches that: verify_translation()
# reads markdown, not meaning.
#
# Rarity is the wrong signal. A changed line is full of words used exactly once
# and hunting those buries the one that matters under forty that do not. What
# marks a borrowed term is that it survives translation at roughly its English
# frequency: "bootloader" appears about as often in the Spanish file as in the
# English one, while "install" appears a fraction as often because Spanish
# translates it. So a term counts as established here when the translation
# keeps it at least half as often as the source uses it, and it is worth
# reporting when a changed line drops it.
#
# Prose only, because counting fenced code makes command names look like
# vocabulary -- which is exactly how "install" and "board" first passed for
# borrowed terms while the heuristic was being tuned.
TERM_MIN_USES = 3
TERM_BORROW_RATIO = 0.5


def prose_only(lines):
    """Markdown reduced to the text a term would actually be translated in."""
    out, fenced = [], False
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```"):
            fenced = not fenced
            out.append("")
            continue
        if fenced or stripped.startswith(("#", "|")):
            out.append("")
            continue
        line = re.sub(r"`[^`]*`", " ", line)
        line = re.sub(r"\]\([^)]*\)", "] ", line)
        line = re.sub(r"https?://\S+", " ", line)
        out.append(re.sub(r"[*_]+", " ", line))
    return out


def term_uses(word, text):
    """How many times a whole word appears, ignoring case."""
    return len(re.findall(r"\b%s\b" % re.escape(word), text, re.IGNORECASE))


def changed_line_numbers(ref, path):
    """1-based line numbers of `path` differing from `ref`; empty if unchanged."""
    cmd = ["git", "diff", "-U0", ref, "--", path]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
    if res.returncode != 0:
        return set()
    numbers = set()
    for match in re.finditer(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", res.stdout, re.M):
        start = int(match.group(1))
        numbers.update(range(start, start + int(match.group(2) or 1)))
    return numbers


def report_term_drift(src_lines, target_lines, target_path, ref):
    """Warns where a changed line drops a term the rest of the file borrows.

    Advisory only: it never fails --verify, because whether a substitution is
    wrong is a question about language that only a reader can settle. Scoped to
    what changed against `ref` -- run over a whole file this finds dozens of
    lines per language, and a check that always complains is one nobody reads.
    """
    changed = changed_line_numbers(ref, target_path)
    if not changed:
        return 0

    src_prose, tgt_prose = prose_only(src_lines), prose_only(target_lines)
    src_text, tgt_text = " ".join(src_prose), " ".join(tgt_prose)

    warnings = 0
    for number in sorted(changed):
        index = number - 1
        if index >= len(src_prose) or index >= len(tgt_prose):
            continue
        if not tgt_prose[index].strip():
            continue
        for word in sorted(set(re.findall(r"[A-Za-z]{5,}", src_prose[index]))):
            kept, original = term_uses(word, tgt_text), term_uses(word, src_text)
            if kept < TERM_MIN_USES or not original:
                continue
            if kept < TERM_BORROW_RATIO * original:
                continue
            if term_uses(word, tgt_prose[index]):
                continue
            print(f"  [term] line {number}: this file keeps '{word}' {kept} times "
                  f"against {original} in English, but this line does not.")
            warnings += 1
    return warnings


def cmd_verify(ref="HEAD"):
    """Verify all translation files against Diretta.md."""
    with open(SRC_PATH, 'r', encoding='utf-8') as f:
        src_lines = f.read().splitlines()
        
    languages = get_languages()
    failures = 0
    print(f"Verifying links in {SRC_PATH}...")
    if report_links(src_lines):
        print(f"  [FAIL] {SRC_PATH} has broken internal links.")
        failures += 1
    else:
        print(f"  [OK] Every internal link in {SRC_PATH} has a heading.")

    for lang in languages:
        target_path = os.path.join(TRANSLATIONS_DIR, f"Diretta-{lang}.md")
        with open(target_path, 'r', encoding='utf-8') as f:
            target_lines = f.read().splitlines()

        print(f"Verifying {target_path}...")
        aligned = verify_translation(src_lines, target_lines)
        bad_links = report_links(src_lines, target_lines, target_path) if aligned else 0
        if aligned and not bad_links:
            print(f"  [OK] {target_path} is fully aligned and verified.")
        elif bad_links:
            print(f"  [FAIL] {target_path} has {bad_links} bad internal link(s). Run --fix-links, "
                  f"then correct by hand anything it leaves.")
            failures += 1
        else:
            print(f"  [FAIL] {target_path} contains alignment or format mismatches.")
            failures += 1
        report_term_drift(src_lines, target_lines, target_path, ref)

    return 1 if failures else 0

def cmd_fix_links():
    """Repair internal links in every translation, then verify."""
    with open(SRC_PATH, 'r', encoding='utf-8') as f:
        src_lines = f.read().splitlines()
    for lang in get_languages():
        target_path = os.path.join(TRANSLATIONS_DIR, f"Diretta-{lang}.md")
        with open(target_path, 'r', encoding='utf-8') as f:
            target_lines = f.read().splitlines()
        if len(target_lines) != len(src_lines):
            print(f"  [Error] {target_path} is not line-aligned; run --sync first. Left unchanged.")
            continue
        fixed = localize_links(src_lines, target_lines, target_path)
        if fixed:
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write("\n".join(target_lines) + "\n")
        print(f"{target_path}: {fixed} link(s) fixed.")
    return cmd_verify()


def main():
    parser = argparse.ArgumentParser(description="Synchronize and manage translation files.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--sync", action="store_true", help="Sync translation files structurally (default action)")
    group.add_argument("--apply", action="store_true", help="Apply translations from todo_*.json files")
    group.add_argument("--verify", action="store_true", help="Verify all translation files against master")
    
    group.add_argument("--fix-links", action="store_true", help="Point translated links at their own headings, then verify")

    parser.add_argument("--ref", default="HEAD", help="Git revision to diff against when syncing, or to scope --verify's terminology check to (default: HEAD)")
    parser.add_argument("--dry-run", action="store_true", help="Report what --sync would do without modifying any files")

    args = parser.parse_args()

    if args.apply:
        rc = cmd_apply()
    elif args.fix_links:
        rc = cmd_fix_links()
    elif args.verify:
        rc = cmd_verify(args.ref)
    else:
        rc = cmd_sync(args.ref, dry_run=args.dry_run)

    sys.exit(rc or 0)

if __name__ == "__main__":
    main()
