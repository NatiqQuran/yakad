#!/usr/bin/env python3
"""Collect verified free fonts for Yakad Fonts.

Language coverage is taken from the Google Fonts language database and checked
against each font's cmap. License text is read from the official license file
or from the font name table. Nothing in this script invents versions or licenses.
"""

from __future__ import annotations

import hashlib
import json
import sys
import re
import shutil
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
CACHE = Path(tempfile.gettempdir()) / "yakad-fonts-build"
LANG_DIR = CACHE / "lang-main" / "Lib" / "gflanguages" / "data" / "languages"
LANG_ARCHIVE_URL = "https://github.com/googlefonts/lang/archive/refs/heads/main.zip"
GF_META = CACHE / "google-fonts-metadata.json"
GF_META_URL = "https://fonts.google.com/metadata/fonts"

UA = {"User-Agent": "YakadFontsCollector/1.0"}

SCRIPT_SUBSET = {
    "Latn": "latin",
    "Arab": "arabic",
    "Armn": "armenian",
    "Beng": "bengali",
    "Cyrl": "cyrillic",
    "Deva": "devanagari",
    "Ethi": "ethiopic",
    "Geor": "georgian",
    "Grek": "greek",
    "Gujr": "gujarati",
    "Guru": "gurmukhi",
    "Hans": "chinese-simplified",
    "Hant": "chinese-traditional",
    "Hani": "chinese-simplified",
    "Hebr": "hebrew",
    "Jpan": "japanese",
    "Kana": "japanese",
    "Hira": "japanese",
    "Khmr": "khmer",
    "Knda": "kannada",
    "Kore": "korean",
    "Hang": "korean",
    "Laoo": "lao",
    "Mlym": "malayalam",
    "Mymr": "myanmar",
    "Orya": "oriya",
    "Sinh": "sinhala",
    "Taml": "tamil",
    "Telu": "telugu",
    "Thai": "thai",
    "Tibt": "tibetan",
    "Cher": "cherokee",
    "Cans": "canadian-aboriginal",
    "Adlm": "adlam",
    "Tfng": "tifinagh",
    "Syrc": "syriac",
    "Thaa": "thaana",
    "Nkoo": "nko",
    "Vaii": "vai",
    "Osge": "osage",
    "Gonm": "masaram-gondi",
    "Rohg": "hanifi-rohingya",
    "Sora": "sora-sompeng",
    "Mtei": "meetei-mayek",
    "Olck": "ol-chiki",
    "Sund": "sundanese",
    "Java": "javanese",
    "Bali": "balinese",
    "Batk": "batak",
    "Bugi": "buginese",
    "Cham": "cham",
    "Kali": "kayah-li",
    "Lana": "tai-tham",
    "Talu": "new-tai-lue",
    "Tale": "tai-le",
    "Tavt": "tai-viet",
    "Lepc": "lepcha",
    "Limb": "limbu",
    "Mong": "mongolian",
    "Phag": "phags-pa",
    "Sylo": "syloti-nagri",
    "Takr": "takri",
    "Tirh": "tirhuta",
    "Gran": "grantha",
    "Saur": "saurashtra",
    "Kthi": "kaithi",
    "Mahj": "mahajani",
    "Shrd": "sharada",
    "Khoj": "khojki",
    "Sind": "khudawadi",
    "Mult": "multani",
    "Modi": "modi",
    "Newa": "newa",
    "Bhks": "bhaiksuki",
    "Marc": "marchen",
    "Soyo": "soyombo",
    "Zanb": "zanabazar-square",
    "Gonm": "masaram-gondi",
    "Gong": "gunjala-gondi",
    "Wcho": "wancho",
    "Mroo": "mro",
    "Tang": "tangut",
    "Nshu": "nushu",
    "Kits": "khitan-small-script",
    "Copt": "coptic",
    "Glag": "glagolitic",
    "Goth": "gothic",
    "Runr": "runic",
    "Ogam": "ogham",
    "Ital": "old-italic",
    "Shaw": "shavian",
    "Dsrt": "deseret",
    "Osma": "osmanya",
    "Bass": "bassa-vah",
    "Mend": "mende-kikakui",
    "Medf": "medefaidrin",
    "Hmng": "pahawh-hmong",
    "Hmnp": "nyiakeng-puachue-hmong",
    "Plrd": "miao",
    "Lisu": "lisu",
    "Yiii": "yi",
    "Bamu": "bamum",
    "Mtei": "meetei-mayek",
    "Cakm": "chakma",
    "Rjng": "rejang",
    "Sund": "sundanese",
    "Tagb": "tagbanwa",
    "Tglg": "tagalog",
    "Hano": "hanunoo",
    "Buhd": "buhid",
    "Bugi": "buginese",
    "Java": "javanese",
    "Bali": "balinese",
    "Saur": "saurashtra",
    "Khar": "kharoshthi",
    "Brah": "brahmi",
    "Sidd": "siddham",
    "Phnx": "phoenician",
    "Samr": "samaritan",
    "Mand": "mandaic",
    "Armi": "imperial-aramaic",
    "Prti": "inscriptional-parthian",
    "Phli": "inscriptional-pahlavi",
    "Avst": "avestan",
    "Xpeo": "old-persian",
    "Ugar": "ugaritic",
    "Xsux": "cuneiform",
    "Egyp": "egyptian-hieroglyphs",
    "Hluw": "anatolian-hieroglyphs",
    "Linb": "linear-b",
    "Lina": "linear-a",
    "Cprt": "cypriot",
    "Lyci": "lycian",
    "Lydi": "lydian",
    "Cari": "carian",
    "Ital": "old-italic",
    "Goth": "gothic",
    "Hung": "old-hungarian",
    "Orkh": "old-turkic",
    "Perm": "old-permic",
    "Sarb": "old-south-arabian",
    "Narb": "old-north-arabian",
    "Palm": "palmyrene",
    "Nbat": "nabataean",
    "Hatr": "hatran",
    "Mani": "manichaean",
    "Elym": "elymaic",
    "Chrs": "chorasmian",
    "Sogd": "sogdian",
    "Sogo": "old-sogdian",
    "Ougr": "old-uyghur",
    "Yezi": "yezidi",
    "Nand": "nandinagari",
    "Dogr": "dogra",
    "Diak": "dives-akuru",
    "Kawi": "kawi",
    "Nagm": "nag-mundari",
    "Sunu": "sundanese",
    "Toto": "toto",
    "Vith": "vithkuqi",
    "Tnsa": "tangsa",
    "Onao": "ol-onal",
    "Krai": "kirat-rai",
    "Gukh": "gurung-khema",
    "Todr": "todhri",
    "Berf": "beria-erfe",
    "Sunu": "sunuwar",
    "Maka": "makasar",
    "Medf": "medefaidrin",
}


def fetch(url: str, dest: Path | None = None, retries: int = 3) -> bytes:
    last_error = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=90) as response:
                data = response.read()
            if dest is not None:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            return data
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Failed to download {url}: {last_error}")


def read_u16(data: bytes, offset: int) -> int:
    return int.from_bytes(data[offset : offset + 2], "big")


def read_u32(data: bytes, offset: int) -> int:
    return int.from_bytes(data[offset : offset + 4], "big")


def font_tables(data: bytes) -> dict[str, tuple[int, int]]:
    if data[:4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1"):
        raise ValueError("Not a TrueType/OpenType font")
    tables = {}
    for index in range(read_u16(data, 4)):
        offset = 12 + index * 16
        tag = data[offset : offset + 4].decode("ascii", "replace")
        tables[tag] = (read_u32(data, offset + 8), read_u32(data, offset + 12))
    return tables


def decode_name(platform: int, payload: bytes) -> str:
    if platform in (0, 3):
        try:
            return payload.decode("utf-16-be")
        except UnicodeDecodeError:
            return payload.decode("latin-1", "replace")
    try:
        return payload.decode("mac_roman")
    except UnicodeDecodeError:
        return payload.decode("latin-1", "replace")


def inspect_font(path: Path) -> dict:
    data = path.read_bytes()
    tables = font_tables(data)
    info = {
        "family": "",
        "fullName": "",
        "version": "",
        "copyright": "",
        "license": "",
        "licenseUrl": "",
        "designer": "",
        "manufacturer": "",
    }
    if "name" in tables:
        name_off, name_len = tables["name"]
        name = data[name_off : name_off + name_len]
        count = read_u16(name, 2)
        string_off = read_u16(name, 4)
        wanted = {
            0: "copyright",
            1: "family",
            4: "fullName",
            5: "version",
            8: "manufacturer",
            9: "designer",
            13: "license",
            14: "licenseUrl",
        }
        for index in range(count):
            rec = 6 + index * 12
            platform = read_u16(name, rec)
            name_id = read_u16(name, rec + 6)
            length = read_u16(name, rec + 8)
            offset = read_u16(name, rec + 10)
            if name_id not in wanted:
                continue
            text = decode_name(platform, name[string_off + offset : string_off + offset + length]).strip()
            key = wanted[name_id]
            if text and (not info[key] or platform == 3):
                info[key] = text
    info["codepoints"] = sorted(cmap_codepoints(data, tables))
    return info


def cmap_codepoints(data: bytes, tables: dict[str, tuple[int, int]]) -> set[int]:
    if "cmap" not in tables:
        return set()
    cmap_off, _ = tables["cmap"]
    cmap = data[cmap_off:]
    num = read_u16(cmap, 2)
    codepoints: set[int] = set()
    for index in range(num):
        rec = 4 + index * 8
        platform = read_u16(cmap, rec)
        encoding = read_u16(cmap, rec + 2)
        offset = read_u32(cmap, rec + 4)
        if not (
            (platform == 0)
            or (platform == 3 and encoding in (1, 10))
        ):
            continue
        fmt = read_u16(cmap, offset)
        if fmt == 4:
            seg_count = read_u16(cmap, offset + 6) // 2
            end_off = offset + 14
            start_off = end_off + 2 + seg_count * 2
            delta_off = start_off + seg_count * 2
            range_off = delta_off + seg_count * 2
            for seg in range(seg_count):
                end = read_u16(cmap, end_off + seg * 2)
                start = read_u16(cmap, start_off + seg * 2)
                delta = read_u16(cmap, delta_off + seg * 2)
                range_offset = read_u16(cmap, range_off + seg * 2)
                if start == 0xFFFF:
                    continue
                for cp in range(start, end + 1):
                    if range_offset == 0:
                        glyph = (cp + delta) & 0xFFFF
                    else:
                        glyph_index_off = range_off + seg * 2 + range_offset + (cp - start) * 2
                        if glyph_index_off + 2 > len(cmap):
                            continue
                        glyph = read_u16(cmap, glyph_index_off)
                        if glyph:
                            glyph = (glyph + delta) & 0xFFFF
                    if glyph:
                        codepoints.add(cp)
        elif fmt == 12:
            n_groups = read_u32(cmap, offset + 12)
            for group in range(n_groups):
                base = offset + 16 + group * 12
                start = read_u32(cmap, base)
                end = read_u32(cmap, base + 4)
                start_glyph = read_u32(cmap, base + 8)
                for cp in range(start, end + 1):
                    if start_glyph + (cp - start):
                        codepoints.add(cp)
        elif fmt == 6:
            first = read_u16(cmap, offset + 6)
            count = read_u16(cmap, offset + 8)
            for i in range(count):
                glyph = read_u16(cmap, offset + 10 + i * 2)
                if glyph:
                    codepoints.add(first + i)
        elif fmt == 0:
            for cp in range(256):
                if cmap[offset + 6 + cp]:
                    codepoints.add(cp)
    return codepoints


def unescape_textproto(value: str) -> str:
    return (
        value.replace(r"\\", "\\")
        .replace(r"\"", '"')
        .replace(r"\n", "\n")
        .replace(r"\t", "\t")
    )


def parse_exemplar_base(text: str) -> list[str]:
    match = re.search(r'base:\s*"((?:\\.|[^"\\])*)"', text)
    if not match:
        return []
    raw = unescape_textproto(match.group(1))
    not_required = set()
    nr = re.search(r'not_required:\s*"((?:\\.|[^"\\])*)"', text)
    if nr:
        not_required = set(expand_exemplar(unescape_textproto(nr.group(1))))
    chars = []
    for char in expand_exemplar(raw):
        if char not in not_required and char not in chars:
            chars.append(char)
    return chars


def expand_exemplar(raw: str) -> list[str]:
    chars: list[str] = []
    tokens = raw.replace("[", " ").replace("]", " ").split()
    for token in tokens:
        if token.startswith("{") and token.endswith("}"):
            chars.extend(list(token[1:-1]))
            continue
        if len(token) == 3 and token[1] == "-":
            start, end = ord(token[0]), ord(token[2])
            if start <= end and end - start < 5000:
                chars.extend(chr(cp) for cp in range(start, end + 1))
                continue
        chars.extend(list(token))
    return chars


def parse_language(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")

    def field(name: str) -> str:
        match = re.search(rf'^{name}:\s*"([^"]*)"', text, re.M)
        return match.group(1) if match else ""

    return {
        "id": field("id") or path.stem,
        "language": field("language"),
        "script": field("script"),
        "name": field("name") or path.stem,
        "autonym": field("autonym"),
        "historical": "historical: true" in text,
        "base": parse_exemplar_base(text),
        "sample": parse_sample_chars(text),
    }


def parse_sample_chars(text: str) -> list[str]:
    chars: list[str] = []
    for match in re.finditer(r'(?:tester|styles|specimen_48):\s*"((?:\\.|[^"\\])*)"', text):
        for char in unescape_textproto(match.group(1)):
            if char.isspace() or char in chars:
                continue
            chars.append(char)
    return chars


def family_slug(family: str) -> str:
    return re.sub(r"[^a-z0-9]", "", family.lower())


def list_family_files(license_dir: str, slug: str) -> list[str]:
    cache = CACHE / "listings" / f"{license_dir}-{slug}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    url = f"https://github.com/google/fonts/tree/main/{license_dir}/{slug}"
    try:
        html = fetch(url).decode("utf-8", "replace")
    except Exception:
        cache.write_text("[]")
        return []
    names = sorted(set(re.findall(rf"{license_dir}/{re.escape(slug)}/([^\"/?#]+)", html)))
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(names))
    return names


def choose_font_file(names: list[str]) -> str | None:
    fonts = [name for name in names if name.lower().endswith((".ttf", ".otf"))]
    if not fonts:
        return None
    upright = [name for name in fonts if "italic" not in name.lower()]
    pool = upright or fonts
    variable = [name for name in pool if "[" in name]
    if variable:
        return sorted(variable, key=len)[0]
    regular = [name for name in pool if "regular" in name.lower()]
    if regular:
        return regular[0]
    return sorted(pool)[0]


def classify_license(text: str) -> tuple[str, str] | None:
    upper = text.upper()
    if "SIL OPEN FONT LICENSE" in upper and "1.1" in text:
        return "OFL-1.1", "SIL Open Font License 1.1"
    if "APACHE LICENSE" in upper and "VERSION 2.0" in upper:
        return "Apache-2.0", "Apache License 2.0"
    if "UBUNTU FONT LICENCE" in upper or "UBUNTU FONT LICENSE" in upper:
        return "UFL-1.0", "Ubuntu Font Licence 1.0"
    return None


def download_google_family(family: str) -> dict | None:
    slug = family_slug(family)
    for license_dir in ("ofl", "apache", "ufl"):
        names = list_family_files(license_dir, slug)
        if not names:
            continue
        font_name = choose_font_file(names)
        license_name = next((name for name in names if name.lower() in {"ofl.txt", "license.txt", "ufl.txt"}), None)
        if not font_name or not license_name:
            return None
        dest_dir = ASSETS / "fonts" / "languages" / slug
        font_path = dest_dir / font_name
        license_path = dest_dir / license_name
        font_urls = [
            f"https://cdn.jsdelivr.net/gh/google/fonts@main/{license_dir}/{slug}/{urllib.request.quote(font_name)}",
            f"https://github.com/google/fonts/raw/main/{license_dir}/{slug}/{urllib.request.quote(font_name)}",
        ]
        license_urls = [
            f"https://cdn.jsdelivr.net/gh/google/fonts@main/{license_dir}/{slug}/{license_name}",
            f"https://raw.githubusercontent.com/google/fonts/main/{license_dir}/{slug}/{license_name}",
        ]
        if not font_path.exists():
            last_error = None
            for font_url in font_urls:
                try:
                    fetch(font_url, font_path)
                    last_error = None
                    break
                except Exception as exc:  # noqa: BLE001
                    last_error = exc
            if last_error:
                raise last_error
        if not license_path.exists():
            last_error = None
            for license_url in license_urls:
                try:
                    fetch(license_url, license_path)
                    last_error = None
                    break
                except Exception as exc:  # noqa: BLE001
                    last_error = exc
            if last_error:
                raise last_error
        license_text = license_path.read_text(encoding="utf-8", errors="replace")
        classified = classify_license(license_text)
        if not classified:
            return None
        info = inspect_font(font_path)
        if not info["version"] or not info["family"]:
            return None
        return {
            "id": slug,
            "family": info["family"] or family,
            "requestedFamily": family,
            "file": str(font_path.relative_to(ROOT)),
            "licenseFile": str(license_path.relative_to(ROOT)),
            "version": info["version"],
            "licenseType": classified[0],
            "licenseReference": classified[1],
            "licenseUrl": "https://openfontlicense.org" if classified[0] == "OFL-1.1" else (
                "https://www.apache.org/licenses/LICENSE-2.0" if classified[0] == "Apache-2.0" else "https://ubuntu.com/legal/font-licence"
            ),
            "commercialUse": True,
            "redistribution": True,
            "modification": True,
            "source": f"https://github.com/google/fonts/tree/main/{license_dir}/{slug}",
            "codepoints": info["codepoints"],
            "copyright": info["copyright"],
        }
    return None


def covers(font: dict, language: dict) -> bool:
    required = language["base"] or language.get("sample") or []
    if not required:
        return False
    codepoints = set(font["codepoints"])
    return all(ord(char) in codepoints for char in required if not char.isspace())


def ensure_language_sources() -> None:
    if not GF_META.exists():
        fetch(GF_META_URL, GF_META)
    if not LANG_DIR.exists():
        archive = CACHE / "lang-main.zip"
        fetch(LANG_ARCHIVE_URL, archive)
        with zipfile.ZipFile(archive) as zipped:
            zipped.extractall(CACHE)


def collect_languages() -> dict:
    ensure_language_sources()
    families = json.loads(GF_META.read_text(encoding="utf-8"))["familyMetadataList"]
    usable = [
        family
        for family in families
        if family.get("isOpenSource") and (family.get("isNoto") or not family.get("isBrandFont"))
    ]
    languages = [parse_language(path) for path in sorted(LANG_DIR.glob("*.textproto"))]
    scripts_needed = {lang["script"] for lang in languages if lang["base"] or lang["sample"]}

    candidates_by_script: dict[str, list[dict]] = {}
    for script in sorted(scripts_needed):
        subset = SCRIPT_SUBSET.get(script)
        pool = []
        for family in usable:
            subsets = set(family.get("subsets") or [])
            if subset and subset in subsets:
                pool.append(family)
            elif family.get("primaryScript") == script:
                pool.append(family)
        # Always consider Noto families for the script, even if subset metadata is thin.
        for family in usable:
            if family.get("isNoto") and (
                family.get("primaryScript") == script or (subset and subset in set(family.get("subsets") or []))
            ):
                pool.append(family)
        unique = {}
        for family in pool:
            unique[family["family"]] = family
        ranked = sorted(unique.values(), key=lambda item: (0 if item.get("isNoto") else 1, item.get("popularity", 10**9)))
        noto = [item for item in ranked if item.get("isNoto")]
        popular = [item for item in ranked if not item.get("isNoto")]
        chosen = []
        seen_families = set()
        for item in noto + popular[:12]:
            if item["family"] not in seen_families:
                chosen.append(item)
                seen_families.add(item["family"])
        candidates_by_script[script] = chosen

    needed_families = []
    seen = set()
    for ranked in candidates_by_script.values():
        for family in ranked:
            if family["family"] not in seen:
                seen.add(family["family"])
                needed_families.append(family["family"])

    print(f"Downloading {len(needed_families)} candidate Google Fonts families")
    downloaded: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = {pool.submit(download_google_family, family): family for family in needed_families}
        for future in as_completed(futures):
            family = futures[future]
            try:
                result = future.result()
            except Exception as exc:  # noqa: BLE001
                print("FAIL", family, exc)
                continue
            if result:
                downloaded[family] = result
                print("OK", family, result["version"], result["licenseType"])
            else:
                print("SKIP", family)

    coverage = []
    incomplete = []
    unverifiable = []
    for language in languages:
        if not language["base"] and not language["sample"]:
            unverifiable.append(language)
            continue
        ranked = candidates_by_script.get(language["script"], [])
        verified = []
        for family in ranked:
            font = downloaded.get(family["family"])
            if font and covers(font, language):
                verified.append(font)
        # Prefer popularity order already present in ranked/downloaded insertion.
        verified_sorted = sorted(
            verified,
            key=lambda font: next(
                (item.get("popularity", 10**9) for item in ranked if item["family"] == font["requestedFamily"]),
                10**9,
            ),
        )
        chosen = []
        seen_ids = set()
        for font in verified_sorted:
            if font["id"] not in seen_ids:
                chosen.append(font)
                seen_ids.add(font["id"])
            if len(chosen) == 2:
                break
        record = {
            "id": language["id"],
            "name": language["name"],
            "language": language["language"],
            "script": language["script"],
            "historical": language["historical"],
            "fonts": [font["family"] for font in chosen],
            "fontIds": [font["id"] for font in chosen],
        }
        if len(chosen) == 2:
            coverage.append(record)
        else:
            incomplete.append(record)

    used_ids = {font_id for row in coverage for font_id in row["fontIds"]}
    fonts = []
    for font in downloaded.values():
        if font["id"] in used_ids:
            supported = [
                row["name"]
                for row in coverage
                if font["id"] in row["fontIds"]
            ]
            item = dict(font)
            item.pop("codepoints", None)
            item["supportedLanguages"] = supported
            item["category"] = "language"
            fonts.append(item)

    return {
        "fonts": fonts,
        "coverage": coverage,
        "incomplete": incomplete,
        "unverifiable": [
            {
                "id": lang["id"],
                "name": lang["name"],
                "script": lang["script"],
                "historical": lang["historical"],
                "reason": "The Google Fonts language record has neither base exemplar characters nor sample text, so language support cannot be verified.",
            }
            for lang in unverifiable
        ],
    }


KFGQPC_FILES = [
    ("naskh-regular", "https://qurancomplex.gov.sa/files/fonts/naskh-regular-2.0.ttf"),
    ("naskh-bold", "https://qurancomplex.gov.sa/files/fonts/naskh-bold-2.0.ttf"),
    ("kufic", "https://qurancomplex.gov.sa/files/fonts/kufic-1.4.ttf"),
    ("kufic-extended", "https://qurancomplex.gov.sa/files/fonts/kufic-extended-1.4.ttf"),
    ("kingdom-regular", "https://qurancomplex.gov.sa/files/fonts/kingdom-regular-0.03.ttf"),
    ("kingdom-bold", "https://qurancomplex.gov.sa/files/fonts/kingdom-bold-0.03.ttf"),
    ("kingdom-extra-bold", "https://qurancomplex.gov.sa/files/fonts/kingdom-extra-bold-0.03.ttf"),
    ("kingdom-heavy", "https://qurancomplex.gov.sa/files/fonts/kingdom-heavy-0.03.ttf"),
    ("kingdom-heading", "https://qurancomplex.gov.sa/files/fonts/kingdom-heading-0.03.ttf"),
    ("screens-light", "https://qurancomplex.gov.sa/files/fonts/screens-and-smart-devices-light-0.01.ttf"),
    ("screens-regular", "https://qurancomplex.gov.sa/files/fonts/screens-and-smart-devices-regular-0.01.ttf"),
    ("screens-bold", "https://qurancomplex.gov.sa/files/fonts/screens-and-smart-devices-bold-0.01.ttf"),
    ("screens-extra-bold", "https://qurancomplex.gov.sa/files/fonts/screens-and-smart-devices-extra-bold-0.01.ttf"),
    ("naskh-dotted", "https://qurancomplex.gov.sa/files/fonts/naskh-dotted-0.02.otf"),
    ("naskh-outlined", "https://qurancomplex.gov.sa/files/fonts/naskh-outlined-0.01.otf"),
    ("sindhi-regular", "https://qurancomplex.gov.sa/files/fonts/sindhi-regular-1.0.ttf"),
    ("sindhi-bold", "https://qurancomplex.gov.sa/files/fonts/sindhi-bold-1.0.ttf"),
    ("decorative", "https://qurancomplex.gov.sa/files/fonts/decorative-1.0.ttf"),
    ("decorative-filled", "https://qurancomplex.gov.sa/files/fonts/decorative-filled-1.0.ttf"),
    ("decorative-outlined", "https://qurancomplex.gov.sa/files/fonts/decorative-outlined-1.0.ttf"),
    ("jalil-dotted", "https://qurancomplex.gov.sa/files/fonts/jalil-dotted-0.1.ttf"),
    ("jalil-undotted", "https://qurancomplex.gov.sa/files/fonts/jalil-undotted-0.1.ttf"),
    ("hafs", "https://qurancomplex.gov.sa/files/fonts/hafs-3.0.zip"),
    ("warsh", "https://qurancomplex.gov.sa/files/fonts/warsh-3.0.zip"),
    ("qalun", "https://qurancomplex.gov.sa/files/fonts/qalun-3.0.zip"),
    ("shubah", "https://qurancomplex.gov.sa/files/fonts/shubah-3.0.zip"),
    ("duri", "https://qurancomplex.gov.sa/files/fonts/duri-2.0.zip"),
    ("susi", "https://qurancomplex.gov.sa/files/fonts/susi-3.0.zip"),
    ("bazzi", "https://qurancomplex.gov.sa/files/fonts/bazzi-3.0.zip"),
    ("hafs-nastaliq", "https://qurancomplex.gov.sa/files/fonts/hafs-nastaliq-0.10.zip"),
]


def collect_kfgqpc() -> list[dict]:
    out_dir = ASSETS / "fonts" / "quran" / "saudi"
    license_dir = ASSETS / "licenses" / "saudi"
    out_dir.mkdir(parents=True, exist_ok=True)
    license_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for key, url in KFGQPC_FILES:
        filename = url.rsplit("/", 1)[-1]
        archive = CACHE / "kfgqpc" / filename
        if not archive.exists():
            fetch(url, archive)
        font_paths = []
        if filename.endswith(".zip"):
            extract_dir = CACHE / "kfgqpc" / key
            extract_dir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(archive) as zipped:
                zipped.extractall(extract_dir)
            font_paths = [
                path
                for path in extract_dir.rglob("*")
                if path.suffix.lower() in {".ttf", ".otf"}
            ]
        else:
            font_paths = [archive]
        for font_path in font_paths:
            info = inspect_font(font_path)
            license_text = info["license"]
            if "Free of Cost" not in license_text or "cannot be Sold, Modified" not in license_text:
                raise RuntimeError(f"KFGQPC license text missing or unexpected in {font_path}")
            dest = out_dir / font_path.name
            shutil.copy2(font_path, dest)
            license_path = license_dir / f"{dest.stem}-EULA.txt"
            license_path.write_text(license_text + "\n", encoding="utf-8")
            arabic = all(ord(char) in set(info["codepoints"]) for char in "ابتثجحخدذرزسشصضطظعغفقكلمنهوي")
            results.append(
                {
                    "id": f"kfgqpc-{dest.stem}",
                    "family": info["family"] or info["fullName"],
                    "fullName": info["fullName"],
                    "file": str(dest.relative_to(ROOT)),
                    "licenseFile": str(license_path.relative_to(ROOT)),
                    "version": info["version"],
                    "licenseType": "KFGQPC-EULA",
                    "licenseReference": "https://qurancomplex.gov.sa/fonts",
                    "commercialUse": "Document use is granted; selling the font software is forbidden.",
                    "redistribution": "Unmodified copies may be distributed free of cost.",
                    "modification": False,
                    "source": url,
                    "supportedLanguages": ["Arabic"] if arabic else [],
                    "category": "saudi-quran",
                    "copyright": info["copyright"],
                    "designer": info["designer"],
                    "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
                }
            )
            print("KFGQPC", info["fullName"], info["version"])
    # Keep legacy package paths working, copied from the official current files.
    legacy = {
        "kufi.ttf": out_dir / "kufic-1.4.ttf",
        "naskh.ttf": out_dir / "naskh-regular-2.0.ttf",
        "naskhBold.ttf": out_dir / "naskh-bold-2.0.ttf",
    }
    # Official filenames may differ after copy; resolve by known official names.
    official_kufi = next(out_dir.glob("kufic-1.4.ttf"), None)
    official_naskh = next(out_dir.glob("naskh-regular-2.0.ttf"), None)
    official_bold = next(out_dir.glob("naskh-bold-2.0.ttf"), None)
    legacy_dir = ASSETS / "fonts"
    if official_kufi:
        shutil.copy2(official_kufi, legacy_dir / "kufi.ttf")
    if official_naskh:
        shutil.copy2(official_naskh, legacy_dir / "naskh.ttf")
    if official_bold:
        shutil.copy2(official_bold, legacy_dir / "naskhBold.ttf")
    return results


def download_zip_fonts(url: str, dest_dir: Path) -> list[Path]:
    archive = CACHE / "zips" / url.rsplit("/", 1)[-1]
    if not archive.exists():
        fetch(url, archive)
    extract_dir = CACHE / "zips" / archive.stem
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zipped:
        zipped.extractall(extract_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    copied = []
    for path in extract_dir.rglob("*"):
        if path.suffix.lower() in {".ttf", ".otf"} and "italic" not in path.name.lower():
            target = dest_dir / path.name
            shutil.copy2(path, target)
            copied.append(target)
        if path.name.lower() in {"ofl.txt", "license.txt", "license", "copying"}:
            shutil.copy2(path, dest_dir / path.name)
    return copied


def collect_special_fonts() -> tuple[list[dict], list[dict]]:
    included = []
    excluded = []

    specials = [
        {
            "id": "noon",
            "category": "iranian-quran",
            "url": "https://github.com/font-store/NoonFont/raw/master/dist/Noon-Regular.ttf",
            "license_url": "https://raw.githubusercontent.com/font-store/NoonFont/master/OFL.txt",
            "source": "https://github.com/font-store/NoonFont",
            "expect": "OFL-1.1",
        },
        {
            "id": "amiri",
            "category": "historical",
            "zip": "https://github.com/aliftype/amiri/releases/download/1.003/Amiri-1.003.zip",
            "source": "https://github.com/aliftype/amiri",
            "expect": "OFL-1.1",
            "prefer": ["Amiri-Regular.ttf", "AmiriQuran.ttf"],
        },
        {
            "id": "qahiri",
            "category": "historical",
            "zip": "https://github.com/aliftype/qahiri/releases/download/v4.00/Qahiri-4.00.zip",
            "source": "https://github.com/aliftype/qahiri",
            "expect": "OFL-1.1",
        },
        {
            "id": "raqq",
            "category": "historical",
            "zip": "https://github.com/aliftype/raqq/releases/download/v2.00/Raqq-2.00.zip",
            "source": "https://github.com/aliftype/raqq",
            "expect": "AGPL-3.0",
        },
        {
            "id": "reemkufi",
            "category": "historical",
            "google": "Reem Kufi",
            "source": "https://github.com/google/fonts/tree/main/ofl/reemkufi",
            "expect": "OFL-1.1",
        },
        {
            "id": "scheherazadenew",
            "category": "historical",
            "google": "Scheherazade New",
            "source": "https://github.com/google/fonts/tree/main/ofl/scheherazadenew",
            "expect": "OFL-1.1",
        },
        {
            "id": "lateef",
            "category": "historical",
            "google": "Lateef",
            "source": "https://github.com/google/fonts/tree/main/ofl/lateef",
            "expect": "OFL-1.1",
        },
        {
            "id": "digitalkhatt-madina",
            "category": "historical",
            "url": "https://github.com/DigitalKhatt/madinafont/releases/download/v1.0.0/madina.otf",
            "license_url": "https://raw.githubusercontent.com/DigitalKhatt/madinafont/main/LICENSE",
            "source": "https://github.com/DigitalKhatt/madinafont",
            "expect": "OFL-1.1",
        },
    ]

    for item in specials:
        dest_dir = ASSETS / "fonts" / item["category"] / item["id"]
        dest_dir.mkdir(parents=True, exist_ok=True)
        font_paths: list[Path] = []
        license_text = ""
        license_path = dest_dir / "LICENSE.txt"
        try:
            if "google" in item:
                downloaded = download_google_family(item["google"])
                if not downloaded:
                    raise RuntimeError("Google Fonts family could not be verified")
                src = ROOT / downloaded["file"]
                target = dest_dir / src.name
                shutil.copy2(src, target)
                font_paths = [target]
                license_text = (ROOT / downloaded["licenseFile"]).read_text(encoding="utf-8")
                license_path.write_text(license_text, encoding="utf-8")
            elif "zip" in item:
                font_paths = download_zip_fonts(item["zip"], dest_dir)
                license_candidates = list(dest_dir.glob("*"))
                license_file = next(
                    (
                        path
                        for path in license_candidates
                        if path.name.lower() in {"ofl.txt", "license.txt", "license", "copying"}
                    ),
                    None,
                )
                if license_file:
                    license_text = license_file.read_text(encoding="utf-8", errors="replace")
                    license_path.write_text(license_text, encoding="utf-8")
            else:
                font_path = dest_dir / item["url"].rsplit("/", 1)[-1]
                if not font_path.exists():
                    fetch(item["url"], font_path)
                font_paths = [font_path]
                license_text = fetch(item["license_url"]).decode("utf-8", "replace")
                license_path.write_text(license_text, encoding="utf-8")
        except Exception as exc:  # noqa: BLE001
            excluded.append({"name": item["id"], "reason": f"Download or license verification failed: {exc}", "source": item["source"]})
            continue

        if item["expect"] == "OFL-1.1":
            classified = classify_license(license_text)
            if not classified or classified[0] != "OFL-1.1":
                # Fall back to the font name table if the archive license file was missing.
                name_license = inspect_font(font_paths[0])["license"] if font_paths else ""
                classified = classify_license(name_license or license_text)
                if classified and classified[0] == "OFL-1.1" and not license_text:
                    license_text = name_license
                    license_path.write_text(license_text, encoding="utf-8")
            if not classified or classified[0] != "OFL-1.1":
                excluded.append({"name": item["id"], "reason": "OFL 1.1 license text could not be verified.", "source": item["source"]})
                continue
            license_type, license_ref = classified
            commercial, redistribution, modification = True, True, True
            license_url = "https://openfontlicense.org"
        elif item["expect"] == "AGPL-3.0":
            if "AFFERO GENERAL PUBLIC LICENSE" not in license_text.upper() and font_paths:
                # Raqq zip may not include LICENSE; fetch the official repository license.
                license_text = fetch("https://raw.githubusercontent.com/aliftype/raqq/main/LICENSE").decode("utf-8", "replace")
                license_path.write_text(license_text, encoding="utf-8")
            if "AFFERO GENERAL PUBLIC LICENSE" not in license_text.upper():
                excluded.append({"name": item["id"], "reason": "AGPL license text could not be verified.", "source": item["source"]})
                continue
            license_type, license_ref = "AGPL-3.0", "GNU Affero General Public License v3.0"
            commercial, redistribution, modification = True, True, True
            license_url = "https://www.gnu.org/licenses/agpl-3.0.html"
        else:
            excluded.append({"name": item["id"], "reason": "Unexpected license expectation.", "source": item["source"]})
            continue

        prefer = item.get("prefer")
        selected_paths = font_paths
        if prefer:
            preferred = [path for path in font_paths if path.name in prefer]
            if preferred:
                selected_paths = preferred
        if not selected_paths:
            excluded.append({"name": item["id"], "reason": "No font file was found in the official download.", "source": item["source"]})
            continue
        for font_path in selected_paths:
            info = inspect_font(font_path)
            arabic = all(ord(char) in set(info["codepoints"]) for char in "ابتثجحخدذرزسشصضطظعغفقكلمنهوي")
            included.append(
                {
                    "id": f"{item['id']}-{font_path.stem}",
                    "family": info["family"] or info["fullName"],
                    "fullName": info["fullName"],
                    "file": str(font_path.relative_to(ROOT)),
                    "licenseFile": str(license_path.relative_to(ROOT)),
                    "version": info["version"],
                    "licenseType": license_type,
                    "licenseReference": license_ref,
                    "licenseUrl": license_url,
                    "commercialUse": commercial,
                    "redistribution": redistribution,
                    "modification": modification,
                    "source": item["source"],
                    "supportedLanguages": ["Arabic"] if arabic else [],
                    "category": item["category"],
                    "copyright": info["copyright"],
                    "designer": info["designer"],
                }
            )
            print("SPECIAL", item["id"], info["fullName"], info["version"], license_type)

    # Qashib, DigitalKhatt Old Madina / IndoPak, Arabeyes Mashq: include only if license verifies.
    extra_attempts = [
        ("qashib", "https://github.com/aliftype/qashib/releases/latest"),
        ("oldmadina", "https://github.com/DigitalKhatt/oldmadinafont/releases/latest"),
        ("indopak", "https://github.com/DigitalKhatt/indopakfont/releases/latest"),
    ]
    for name, api in extra_attempts:
        try:
            release = json.loads(fetch(api).decode("utf-8"))
            assets = release.get("assets") or []
            zip_asset = next((asset for asset in assets if asset["name"].lower().endswith(".zip")), None)
            font_asset = next((asset for asset in assets if asset["name"].lower().endswith((".ttf", ".otf"))), None)
            dest_dir = ASSETS / "fonts" / "historical" / name
            dest_dir.mkdir(parents=True, exist_ok=True)
            font_paths = []
            if zip_asset:
                font_paths = download_zip_fonts(zip_asset["browser_download_url"], dest_dir)
            elif font_asset:
                font_path = dest_dir / font_asset["name"]
                fetch(font_asset["browser_download_url"], font_path)
                font_paths = [font_path]
            else:
                raise RuntimeError("No release font asset")
            license_text = ""
            for candidate in (
                dest_dir / "OFL.txt",
                dest_dir / "LICENSE.txt",
                dest_dir / "LICENSE",
            ):
                if candidate.exists():
                    license_text = candidate.read_text(encoding="utf-8", errors="replace")
                    break
            if not license_text and name == "qashib":
                license_text = fetch("https://raw.githubusercontent.com/aliftype/qashib/main/LICENSE").decode("utf-8", "replace")
            if not license_text and name in {"oldmadina", "indopak"}:
                repo = "oldmadinafont" if name == "oldmadina" else "indopakfont"
                try:
                    license_text = fetch(f"https://raw.githubusercontent.com/DigitalKhatt/{repo}/main/LICENSE").decode("utf-8", "replace")
                except Exception:
                    license_text = fetch(f"https://raw.githubusercontent.com/DigitalKhatt/{repo}/main/OFL.txt").decode("utf-8", "replace")
            license_path = dest_dir / "LICENSE.txt"
            license_path.write_text(license_text, encoding="utf-8")
            if name == "qashib":
                if "AFFERO GENERAL PUBLIC LICENSE" not in license_text.upper():
                    raise RuntimeError("AGPL not verified")
                license_type, license_ref, license_url = "AGPL-3.0", "GNU Affero General Public License v3.0", "https://www.gnu.org/licenses/agpl-3.0.html"
            else:
                classified = classify_license(license_text)
                if not classified:
                    raise RuntimeError("OFL not verified")
                license_type, license_ref = classified
                license_url = "https://openfontlicense.org"
            for font_path in font_paths:
                if font_path.suffix.lower() not in {".ttf", ".otf"}:
                    continue
                info = inspect_font(font_path)
                arabic = all(ord(char) in set(info["codepoints"]) for char in "ابتثجحخدذرزسشصضطظعغفقكلمنهوي")
                included.append(
                    {
                        "id": f"{name}-{font_path.stem}",
                        "family": info["family"] or info["fullName"],
                        "fullName": info["fullName"],
                        "file": str(font_path.relative_to(ROOT)),
                        "licenseFile": str(license_path.relative_to(ROOT)),
                        "version": info["version"],
                        "licenseType": license_type,
                        "licenseReference": license_ref,
                        "licenseUrl": license_url,
                        "commercialUse": True,
                        "redistribution": True,
                        "modification": True,
                        "source": api.replace("/releases/latest", ""),
                        "supportedLanguages": ["Arabic"] if arabic else [],
                        "category": "historical",
                        "copyright": info["copyright"],
                        "designer": info["designer"],
                    }
                )
                print("EXTRA", name, info["fullName"], info["version"], license_type)
        except Exception as exc:  # noqa: BLE001
            excluded.append({"name": name, "reason": f"Could not verify and include: {exc}", "source": api})

    # Arabeyes Mashq
    try:
        archive = CACHE / "ae_fonts_2.0.tar.bz2"
        if not archive.exists():
            fetch("https://downloads.sourceforge.net/project/arabeyes/Fonts/ae_fonts/ae_fonts_2.0.tar.bz2", archive)
        import tarfile

        extract_dir = CACHE / "arabeyes"
        if extract_dir.exists():
            shutil.rmtree(extract_dir)
        extract_dir.mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive, "r:bz2") as tar:
            tar.extractall(extract_dir)
        mashq_files = [path for path in extract_dir.rglob("ae_Mashq*.ttf")]
        license_files = [path for path in extract_dir.rglob("*") if path.name.lower() in {"license", "copying", "gpl.txt"} or "gpl" in path.name.lower()]
        license_text = ""
        for path in license_files:
            text = path.read_text(encoding="utf-8", errors="replace")
            if "GNU GENERAL PUBLIC LICENSE" in text.upper() or "font exception" in text.lower() or "GPL" in text:
                license_text = text
                break
        if not mashq_files:
            raise RuntimeError("ae_Mashq font files were not found in the official Arabeyes archive")
        info0 = inspect_font(mashq_files[0])
        if not license_text:
            license_text = info0["license"]
        if "GPL" not in license_text.upper() and "GENERAL PUBLIC LICENSE" not in license_text.upper():
            raise RuntimeError("Arabeyes GPL license could not be verified from the archive or font metadata")
        dest_dir = ASSETS / "fonts" / "historical" / "ae-mashq"
        dest_dir.mkdir(parents=True, exist_ok=True)
        license_path = dest_dir / "LICENSE.txt"
        license_path.write_text(license_text, encoding="utf-8")
        for font_path in mashq_files:
            target = dest_dir / font_path.name
            shutil.copy2(font_path, target)
            info = inspect_font(target)
            included.append(
                {
                    "id": f"ae-mashq-{target.stem}",
                    "family": info["family"] or info["fullName"],
                    "fullName": info["fullName"],
                    "file": str(target.relative_to(ROOT)),
                    "licenseFile": str(license_path.relative_to(ROOT)),
                    "version": info["version"],
                    "licenseType": "GPL",
                    "licenseReference": "GNU General Public License, with the Arabeyes font exception where stated in the license file",
                    "licenseUrl": info["licenseUrl"] or "https://www.gnu.org/licenses/gpl-2.0.html",
                    "commercialUse": True,
                    "redistribution": True,
                    "modification": True,
                    "source": "https://sourceforge.net/projects/arabeyes/files/Fonts/ae_fonts/",
                    "supportedLanguages": ["Arabic"] if all(ord(ch) in set(info["codepoints"]) for ch in "ابتثجحخدذرزسشصضطظعغفقكلمنهوي") else [],
                    "category": "historical",
                    "copyright": info["copyright"],
                    "designer": info["designer"],
                }
            )
            print("MASHQ", info["fullName"], info["version"])
    except Exception as exc:  # noqa: BLE001
        excluded.append({"name": "ae_Mashq", "reason": f"Could not verify and include: {exc}", "source": "https://www.arabeyes.org/Khotot"})

    excluded.extend(
        [
            {
                "name": "Vazeh / واضح",
                "reason": "Official site describes the font, but no official license text or verified redistribution terms were found.",
                "source": "https://vazeh.org/font/",
            },
            {
                "name": "Neirizi / نیریزی",
                "reason": "The embedded license limits use to a workstation and forbids copying or distribution. Free download listings do not override that notice.",
                "source": "https://fontnegar.ir/font-neirizi/",
            },
            {
                "name": "Quran Taha (Iranian Supreme Council of ICT)",
                "reason": "The original official download is no longer available, and the license could not be verified from an official file.",
                "source": "https://www.scict.ir",
            },
            {
                "name": "Hijazi",
                "reason": "The font metadata states Creative Commons Attribution-NonCommercial 4.0. Commercial use is not granted.",
                "source": "https://github.com/khalidalabdullah/hijazifont",
            },
            {
                "name": "Samarqand (OpenQuran / Hanif)",
                "reason": "The font notice says free for non-commercial use. Commercial use is not granted.",
                "source": "https://hanif.de/?p=1027",
            },
            {
                "name": "Aljazm Samarqand",
                "reason": "Official terms reserve all rights and forbid use outside the Aljazm app and website without written permission.",
                "source": "https://www.aljazm.com/ar/terms",
            },
            {
                "name": "PDMS Saleem Quran Font",
                "reason": "The EULA forbids distribution without a PDMS distribution license and forbids modification.",
                "source": "https://pakdata.com/products/arabicfont",
            },
            {
                "name": "Me Quran",
                "reason": "Tanzil states that the font is for personal and non-commercial use.",
                "source": "https://tanzil.ca/docs/me_quran_font",
            },
            {
                "name": "Arabetics Mashq family",
                "reason": "These fonts are commercially licensed. A free download with commercial and redistribution rights was not verified.",
                "source": "https://kuficpedia.org/mashq-font/",
            },
        ]
    )
    return included, excluded


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / "listings").mkdir(parents=True, exist_ok=True)
    languages_only = "--languages-only" in sys.argv
    if languages_only:
        previous = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        saudi = [font for font in previous["fonts"] if font["category"] == "saudi-quran"]
        special = [font for font in previous["fonts"] if font["category"] in {"historical", "iranian-quran"}]
        excluded = previous["excluded"]
    else:
        print("Collecting Saudi fonts")
        saudi = collect_kfgqpc()
        print("Collecting Iranian and historical fonts")
        special, excluded = collect_special_fonts()
    print("Collecting language fonts")
    languages = collect_languages()
    catalog = {
        "generatedFrom": {
            "googleFontsMetadata": "https://fonts.google.com/metadata/fonts",
            "googleFontsLanguages": "https://github.com/googlefonts/lang",
            "saudiFonts": "https://qurancomplex.gov.sa/fonts",
        },
        "fonts": saudi + special + languages["fonts"],
        "languageCoverage": languages["coverage"],
        "languagesWithoutTwoVerifiedFonts": languages["incomplete"],
        "languagesWithoutVerifiableExemplars": languages["unverifiable"],
        "excluded": excluded,
    }
    catalog_path = ROOT / "catalog.json"
    # Drop bulky fields if any remain.
    catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Wrote", catalog_path)
    print("fonts", len(catalog["fonts"]))
    print("languages with two fonts", len(catalog["languageCoverage"]))
    print("incomplete", len(catalog["languagesWithoutTwoVerifiedFonts"]))
    print("unverifiable", len(catalog["languagesWithoutVerifiableExemplars"]))


if __name__ == "__main__":
    main()
