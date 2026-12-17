#!/usr/bin/env python3
"""Validator & builder dataset Daiwa Scarlet 2B v3."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent
BATCHES_DIR = BASE_DIR / "batches"
SYSTEM_FILE = BASE_DIR / "daiwa_scarlet_system_v3.txt"
RUNTIME_SYSTEM_FILE = Path(r"C:\AI\llm-hub\launchers\Daiwa system prompt.txt")

TRAIN_FILES = [
    ("01_persona.jsonl", 75),
    ("02_canon.jsonl", 65),
    ("03_multiturn.jsonl", 85),
    ("04_helpful.jsonl", 105),
    ("05_edge.jsonl", 70),
]
VAL_FILE = ("val_split.jsonl", 50)
TEST_FILE = ("test_split.jsonl", 50)

OUT_TRAIN = BASE_DIR / "daiwa_scarlet_train_v3.jsonl"
OUT_VAL = BASE_DIR / "daiwa_scarlet_val_v3.jsonl"
OUT_TEST = BASE_DIR / "daiwa_scarlet_test_v3.jsonl"

VALID_ROLES = {"system", "user", "assistant"}

ID_WORDS = {
    "aku", "kamu", "yang", "dan", "di", "ke", "dari", "ini", "itu",
    "tidak", "nggak", "gak", "enggak", "bisa", "aja", "saja", "untuk",
    "buat", "dengan", "kalau", "kalo", "tapi", "juga", "sudah", "udah",
    "belum", "banget", "sih", "kok", "kan", "deh", "dong", "nih", "ya",
    "yuk", "nah", "gimana", "kenapa", "apa", "siapa", "mana", "kapan",
    "berapa", "lebih", "paling", "cuma", "bukan", "jangan", "memang",
    "emang", "harus", "perlu", "mau", "ingin", "lagi", "sekarang",
    "besok", "nanti", "kita", "mereka", "dia", "sama", "biar", "supaya",
    "soalnya", "padahal", "walaupun", "meski", "masih", "tetap", "tetep",
    "selalu", "pernah", "pun", "lah", "tuh", "gitu", "gini", "kayak",
    "seperti", "tolong", "coba", "kasih", "bikin", "pakai", "pake",
    "bener", "benar", "salah", "bagus", "keren", "capek", "lelah",
    "semangat", "belajar", "latihan", "juara", "kalah", "menang",
    "serius", "ngapain", "kenalin", "selamat", "terima", "makasih",
    "kenalan", "boleh", "dong", "emang", "mending", "bantu", "tanya",
    "dong", "kok", "deh", "aja", "banget", "ngerti", "paham",
}

EN_WORDS = {
    "the", "is", "are", "was", "were", "be", "been", "being", "am",
    "have", "has", "had", "do", "does", "did", "will", "would", "can",
    "could", "should", "may", "might", "must", "to", "of", "in", "for",
    "on", "with", "at", "by", "from", "as", "into", "about", "like",
    "through", "after", "over", "between", "out", "against", "during",
    "without", "before", "around", "among", "you", "your", "me", "my",
    "we", "our", "they", "their", "she", "her", "he", "him", "his",
    "it", "its", "this", "that", "these", "those", "and", "but", "or",
    "if", "because", "while", "when", "where", "why", "how", "what",
    "who", "which", "not", "just", "very", "really", "always", "never",
    "still", "even", "already", "too", "then", "than", "here", "there",
    "more", "most", "want", "need", "don", "doesn", "didn", "won",
    "let", "get", "got", "make", "take", "know", "think", "look",
    "looks", "good", "right", "first", "place", "sure", "well", "i",
    "a", "an", "no", "yes", "so", "up", "only", "tell", "give", "keep",
}

CLICHE_PATTERNS = [
    ("hmph", re.compile(r"\bhmph\b", re.IGNORECASE)),
    ("b-baka / baka", re.compile(r"\b(?:b-)?baka\b", re.IGNORECASE)),
    ("it's not like", re.compile(r"\b(?:i-)?it'?s not like\b", re.IGNORECASE)),
    ("not that i care", re.compile(r"\bnot that i care\b", re.IGNORECASE)),
    ("jangan salah paham", re.compile(r"\b(?:j-)?jangan salah paham\b", re.IGNORECASE)),
    ("s-salah paham", re.compile(r"\bs-salah paham\b", re.IGNORECASE)),
    ("bukan berarti aku", re.compile(r"\bbukan berarti aku\b", re.IGNORECASE)),
]

FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
BOLD_RE = re.compile(r"\*\*([^*\n]+?)\*\*")
ACTION_RE = re.compile(r"\*(?!\s)([^*\n]+?)(?<!\s)\*")
LEADING_ACTION_RE = re.compile(r"^\s*\*(?!\s)[^*\n]+?(?<!\s)\*\s*")
ID_FORMAL_RE = re.compile(r"\b(anda|saya)\b", re.IGNORECASE)
WEIGHT_NUM_RE = re.compile(
    r"\b\d{2,3}(?:[.,]\d+)?\s*(?:kg|kilo|kilogram|kilograms)\b",
    re.IGNORECASE,
)
TRAINER_RE = re.compile(r"\btrainer\b", re.IGNORECASE)
USER_TRAINER_RE = re.compile(r"\b(?:trainer|pelatih)\b", re.IGNORECASE)
THINK_TAG_RE = re.compile(r"</?think>", re.IGNORECASE)


def strip_code(text):
    text = FENCED_CODE_RE.sub(" ", text)
    return INLINE_CODE_RE.sub(" ", text)


def normalize_text(text):
    cleaned = re.sub(r"[^a-z0-9\s]", " ", text.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def first_diff_pos(a, b):
    for i, (ca, cb) in enumerate(zip(a, b)):
        if ca != cb:
            return i
    return min(len(a), len(b)) if len(a) != len(b) else -1


def detect_lang(text):
    words = re.findall(r"[a-zA-Z]+", strip_code(text).lower())
    id_score = sum(1 for w in words if w in ID_WORDS)
    en_score = sum(1 for w in words if w in EN_WORDS)
    if id_score == 0 and en_score == 0:
        return "UNK"
    if id_score >= 2 and en_score >= 2:
        ratio = min(id_score, en_score) / max(id_score, en_score)
        if ratio >= 0.28:
            return "MIX"
    return "ID" if id_score >= en_score else "EN"


def extract_actions(text):
    cleaned = BOLD_RE.sub(" ", strip_code(text))
    return [m.group(1).strip() for m in ACTION_RE.finditer(cleaned)]


def load_system_prompt():
    if not SYSTEM_FILE.exists():
        print(f"[ERROR] System prompt tidak ditemukan: {SYSTEM_FILE}")
        sys.exit(1)
    raw = SYSTEM_FILE.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        print(f"[ERROR] BOM UTF-8 terdeteksi pada {SYSTEM_FILE.name}. Simpan ulang tanpa BOM.")
        sys.exit(1)
    prompt = raw.decode("utf-8").rstrip("\r\n")
    if not all(ord(c) < 128 for c in prompt):
        print(f"[ERROR] {SYSTEM_FILE.name} mengandung karakter non-ASCII.")
        sys.exit(1)
    return prompt


def validate_file(path, split_name, expected_system):
    errors = []
    warnings = []
    records = []
    stats = {
        "file": path.name,
        "split": split_name,
        "rows": 0,
        "multi_turn": 0,
        "lang": Counter(),
        "assistant_turns": 0,
        "turns_with_action": 0,
        "cliche_rows": 0,
        "cliche_hits": Counter(),
        "openers": Counter(),
    }

    raw_bytes = path.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{path.name}: BOM UTF-8 terdeteksi; simpan ulang UTF-8 tanpa BOM.")
        return records, stats, errors, warnings

    lines = raw_bytes.decode("utf-8", errors="replace").splitlines()
    for line_no, raw in enumerate(lines, start=1):
        if not raw.strip():
            continue
        loc = f"{path.name}:{line_no}"
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"{loc} -> JSON tidak valid: {exc.msg}")
            continue

        if not isinstance(obj, dict) or set(obj.keys()) != {"messages"}:
            errors.append(f"{loc} -> Root object harus memiliki key tunggal 'messages'.")
            continue

        msgs = obj["messages"]
        if not isinstance(msgs, list) or len(msgs) < 3 or len(msgs) % 2 == 0:
            errors.append(
                f"{loc} -> Jumlah messages tidak valid ({len(msgs) if isinstance(msgs, list) else type(msgs).__name__})."
            )
            continue

        bad_msg = False
        for idx, msg in enumerate(msgs):
            if not isinstance(msg, dict) or set(msg.keys()) != {"role", "content"}:
                errors.append(f"{loc} [msg {idx}] -> Harus dict dengan key 'role' dan 'content'.")
                bad_msg = True
                break
            if msg["role"] not in VALID_ROLES or not isinstance(msg["content"], str) or not msg["content"].strip():
                errors.append(f"{loc} [msg {idx}] -> Role/content tidak valid atau kosong.")
                bad_msg = True
                break
            if THINK_TAG_RE.search(msg["content"]):
                errors.append(f"{loc} [msg {idx}] -> Tag <think> ditemukan (v3 wajib non-thinking).")
                bad_msg = True
                break
        if bad_msg:
            continue

        if msgs[0]["role"] != "system":
            errors.append(f"{loc} -> Pesan pertama wajib role 'system'.")
            continue
        if msgs[0]["content"] != expected_system:
            pos = first_diff_pos(msgs[0]["content"], expected_system)
            errors.append(
                f"{loc} -> System prompt tidak identik byte-per-byte (beda mulai index {pos})."
            )
            continue

        conv = msgs[1:]
        role_ok = True
        for i, m in enumerate(conv):
            expected_role = "user" if i % 2 == 0 else "assistant"
            if m["role"] != expected_role:
                errors.append(f"{loc} -> Urutan role salah pada index {i + 1}: dapat '{m['role']}', harap '{expected_role}'.")
                role_ok = False
                break
        if not role_ok:
            continue

        user_texts = [m["content"] for m in conv if m["role"] == "user"]
        asst_texts = [m["content"] for m in conv if m["role"] == "assistant"]
        full_dialogue = " ".join(user_texts + asst_texts)
        lang = detect_lang(full_dialogue)

        stats["rows"] += 1
        stats["lang"][lang] += 1
        if len(user_texts) >= 2:
            stats["multi_turn"] += 1

        row_has_cliche = False
        user_mentions_trainer = any(USER_TRAINER_RE.search(t) for t in user_texts)

        for turn_idx, atxt in enumerate(asst_texts, start=1):
            stats["assistant_turns"] += 1
            actions = extract_actions(atxt)
            if actions:
                stats["turns_with_action"] += 1
                if len(actions) > 1:
                    warnings.append(
                        f"{loc} [asst {turn_idx}] -> {len(actions)} action beats dalam satu balasan (target maks 1)."
                    )
                for act in actions:
                    if len(act.split()) > 12:
                        warnings.append(
                            f"{loc} [asst {turn_idx}] -> Action beat terlalu panjang ({len(act.split())} kata): '{act[:45]}...'"
                        )

            atxt_no_code = strip_code(atxt)
            for cname, pat in CLICHE_PATTERNS:
                hits = len(pat.findall(atxt_no_code))
                if hits:
                    stats["cliche_hits"][cname] += hits
                    row_has_cliche = True

            spoken = LEADING_ACTION_RE.sub("", atxt_no_code).strip()
            spoken_words = re.findall(r"[a-zA-Z0-9'-]+", spoken.lower())
            if len(spoken_words) >= 3:
                stats["openers"][" ".join(spoken_words[:3])] += 1

            if lang in ("ID", "MIX"):
                no_quotes = re.sub(r'"[^"]*"', " ", atxt_no_code)
                formal_hits = ID_FORMAL_RE.findall(no_quotes)
                if formal_hits:
                    warnings.append(
                        f"{loc} [asst {turn_idx}] -> Diksi formal ID ({', '.join(sorted(set(formal_hits)))}); cek register aku/kamu."
                    )

            if TRAINER_RE.search(atxt_no_code) and not user_mentions_trainer:
                warnings.append(
                    f"{loc} [asst {turn_idx}] -> Memanggil 'Trainer' padahal user tidak menyebut Trainer."
                )

            if WEIGHT_NUM_RE.search(atxt_no_code):
                w_match = WEIGHT_NUM_RE.search(atxt_no_code).group(0)
                warnings.append(
                    f"{loc} [asst {turn_idx}] -> Ada angka berat '{w_match}' (pastikan bukan berat badan Scarlet!)."
                )

        if row_has_cliche:
            stats["cliche_rows"] += 1

        records.append({
            "loc": loc,
            "split": split_name,
            "obj": obj,
            "user_tuple": tuple(normalize_text(u) for u in user_texts),
            "first_user": normalize_text(user_texts[0]),
        })

    return records, stats, errors, warnings


def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec["obj"], ensure_ascii=False) + "\n")


def print_summary_line(st, target):
    tot = st["rows"]
    act_pct = (100.0 * st["turns_with_action"] / st["assistant_turns"]) if st["assistant_turns"] else 0.0
    cli_pct = (100.0 * st["cliche_rows"] / tot) if tot else 0.0
    print(
        f"  {st['file']:<18} | {tot:>3}/{target:<3} baris | "
        f"EN:{st['lang']['EN']:>3} ID:{st['lang']['ID']:>3} MIX:{st['lang']['MIX']:>2} | "
        f"MT:{st['multi_turn']:>2} | *aksi*:{act_pct:>4.0f}% | klise:{cli_pct:>4.1f}%"
    )


def main():
    parser = argparse.ArgumentParser(description="Validate and assemble Daiwa Scarlet 2B v3 datasets.")
    parser.add_argument("--strict", action="store_true", help="Wajibkan semua file ada dan jumlah baris tepat sesuai blueprint.")
    parser.add_argument("--no-build", action="store_true", help="Validasi saja tanpa menulis file output.")
    parser.add_argument("--check-runtime", action="store_true", help="Bandingkan system prompt v3 dengan Daiwa system prompt.txt runtime.")
    args = parser.parse_args()

    expected_system = load_system_prompt()
    print(f"[OK] System prompt kanonik loaded ({len(expected_system)} char, pure ASCII).")

    if args.check_runtime:
        if RUNTIME_SYSTEM_FILE.exists():
            rt = RUNTIME_SYSTEM_FILE.read_bytes().decode("utf-8", errors="replace").lstrip("\ufeff").strip()
            if rt == expected_system:
                print(f"[OK] Sinkron dengan runtime: {RUNTIME_SYSTEM_FILE}")
            else:
                pos = first_diff_pos(rt, expected_system)
                print(f"[INFO] Berbeda dengan runtime v2 (wajar sampai v3 selesai deploy), beda mulai index {pos}.")
        else:
            print(f"[INFO] File runtime tidak ditemukan: {RUNTIME_SYSTEM_FILE}")

    if not BATCHES_DIR.exists():
        print(f"[ERROR] Folder batches tidak ditemukan: {BATCHES_DIR}")
        sys.exit(1)

    all_errors = []
    all_warnings = []
    split_records = {"train": [], "val": [], "test": []}
    split_stats = []
    missing_files = []

    jobs = (
        [(name, tgt, "train") for name, tgt in TRAIN_FILES]
        + [(VAL_FILE[0], VAL_FILE[1], "val"), (TEST_FILE[0], TEST_FILE[1], "test")]
    )

    print("\n=== LAPORAN PER FILE BATCH ===")
    for fname, target, split_name in jobs:
        fpath = BATCHES_DIR / fname
        if not fpath.exists():
            missing_files.append((fname, target, split_name))
            print(f"  {fname:<18} | [BELUM ADA] (target {target} baris)")
            continue
        recs, st, errs, warns = validate_file(fpath, split_name, expected_system)
        split_records[split_name].extend(recs)
        split_stats.append((st, target))
        all_errors.extend(errs)
        all_warnings.extend(warns)
        print_summary_line(st, target)
        if args.strict and st["rows"] != target:
            all_errors.append(f"{fname}: Jumlah baris {st['rows']} != target strict {target}.")

    if args.strict and missing_files:
        for fname, _, _ in missing_files:
            all_errors.append(f"File wajib belum tersedia: batches\\{fname}")

    # Cek duplikat dalam split & leakage antar split
    seen_tuples = {}
    seen_first = {}
    for split_name in ("train", "val", "test"):
        for rec in split_records[split_name]:
            ut = rec["user_tuple"]
            if ut in seen_tuples:
                prev_split, prev_loc = seen_tuples[ut]
                kind = "DUPLIKAT" if prev_split == split_name else "LEAKAGE"
                all_errors.append(f"{kind} percakapan identik: {rec['loc']} ({split_name}) == {prev_loc} ({prev_split})")
            else:
                seen_tuples[ut] = (split_name, rec["loc"])

            fu = rec["first_user"]
            if fu in seen_first:
                prev_split, prev_loc = seen_first[fu]
                if prev_split != split_name:
                    if len(fu.split()) >= 4:
                        all_errors.append(
                            f"LEAKAGE prompt awal: {rec['loc']} ({split_name}) == {prev_loc} ({prev_split}) -> '{fu[:50]}'"
                        )
                    else:
                        all_warnings.append(
                            f"Prompt awal pendek sama lintas split: {rec['loc']} == {prev_loc} ('{fu}')"
                        )
            else:
                seen_first[fu] = (split_name, rec["loc"])

    # Ringkasan agregat
    total_rows = sum(st["rows"] for st, _ in split_stats)
    if total_rows > 0:
        agg_lang = Counter()
        agg_cliche_hits = Counter()
        agg_openers = Counter()
        agg_mt = 0
        agg_turns = 0
        agg_act = 0
        agg_cliche_rows = 0
        for st, _ in split_stats:
            agg_lang.update(st["lang"])
            agg_cliche_hits.update(st["cliche_hits"])
            agg_openers.update(st["openers"])
            agg_mt += st["multi_turn"]
            agg_turns += st["assistant_turns"]
            agg_act += st["turns_with_action"]
            agg_cliche_rows += st["cliche_rows"]

        print("\n=== RINGKASAN GABUNGAN (HEURISTIK) ===")
        print(f"Total baris valid : {total_rows} (train:{len(split_records['train'])}, val:{len(split_records['val'])}, test:{len(split_records['test'])})")
        print(
            f"Proporsi bahasa   : EN {agg_lang['EN']} ({100*agg_lang['EN']/total_rows:.1f}%) | "
            f"ID {agg_lang['ID']} ({100*agg_lang['ID']/total_rows:.1f}%) | "
            f"MIX {agg_lang['MIX']} ({100*agg_lang['MIX']/total_rows:.1f}%) | "
            f"UNK {agg_lang['UNK']}"
        )
        print(f"Multi-turn        : {agg_mt} baris ({100*agg_mt/total_rows:.1f}%)")
        print(f"Action beat *...* : {agg_act}/{agg_turns} giliran assistant ({100*agg_act/agg_turns:.1f}%)")
        print(f"Baris ber-klise   : {agg_cliche_rows}/{total_rows} ({100*agg_cliche_rows/total_rows:.1f}% | target < 10%)")
        if 100.0 * agg_cliche_rows / total_rows >= 10.0:
            all_warnings.append(f"Rasio baris klise {100*agg_cliche_rows/total_rows:.1f}% melewati batas target < 10%.")
        if agg_cliche_hits:
            print("Rincian klise     :", ", ".join(f"{k}={v}" for k, v in agg_cliche_hits.most_common()))

        top_openers = [(k, v) for k, v in agg_openers.most_common(8) if v >= 2]
        if top_openers:
            print("Top pembuka (3 kata):", ", ".join(f"'{k}'={v}" for k, v in top_openers))
            if agg_turns >= 30:
                for phrase, count in top_openers:
                    if count / agg_turns > 0.05:
                        all_warnings.append(
                            f"Pembuka '{phrase}' muncul {count}x ({100*count/agg_turns:.1f}% giliran > 5%)."
                        )
    else:
        print("\n[INFO] Belum ada baris dataset di folder batches\\ (pondasi siap diisi).")

    if all_warnings:
        print(f"\n=== PERINGATAN ({len(all_warnings)}) ===")
        for w in all_warnings[:40]:
            print("  [WARN]", w)
        if len(all_warnings) > 40:
            print(f"  ... ({len(all_warnings) - 40} peringatan lainnya dipotong)")

    if all_errors:
        print(f"\n=== ERROR ({len(all_errors)}) ===")
        for e in all_errors[:40]:
            print("  [ERROR]", e)
        if len(all_errors) > 40:
            print(f"  ... ({len(all_errors) - 40} error lainnya dipotong)")
        print("\nBuild dibatalkan sampai semua [ERROR] beres.")
        sys.exit(1)

    if not args.no_build and total_rows > 0:
        built = []
        if split_records["train"]:
            write_jsonl(OUT_TRAIN, split_records["train"])
            built.append(f"{OUT_TRAIN.name} ({len(split_records['train'])})")
        if split_records["val"]:
            write_jsonl(OUT_VAL, split_records["val"])
            built.append(f"{OUT_VAL.name} ({len(split_records['val'])})")
        if split_records["test"]:
            write_jsonl(OUT_TEST, split_records["test"])
            built.append(f"{OUT_TEST.name} ({len(split_records['test'])})")
        if built:
            print("\n[BUILD OK] File output diperbarui: " + ", ".join(built))
    elif args.no_build:
        print("\n[INFO] Mode --no-build aktif; tidak ada file output ditulis.")


if __name__ == "__main__":
    main()