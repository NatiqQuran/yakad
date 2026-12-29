#!/usr/bin/env python3
"""Normalize the font catalog, add verified historical fonts, and write FONTS.md."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_fonts import ROOT, ASSETS, inspect_font, classify_license

CATALOG = ROOT / "catalog.json"


def add_font(catalog: dict, record: dict) -> None:
    catalog["fonts"] = [font for font in catalog["fonts"] if font["id"] != record["id"]]
    catalog["fonts"].append(record)


def historical_record(font_id: str, path: Path, license_path: Path, license_type: str, license_ref: str, license_url: str, source: str, commercial, redistribution, modification) -> dict:
    info = inspect_font(path)
    arabic = all(ord(char) in set(info["codepoints"]) for char in "ابتثجحخدذرزسشصضطظعغفقكلمنهوي")
    return {
        "id": font_id,
        "family": info["family"] or info["fullName"],
        "fullName": info["fullName"],
        "file": str(path.relative_to(ROOT)),
        "licenseFile": str(license_path.relative_to(ROOT)),
        "version": info["version"],
        "licenseType": license_type,
        "licenseReference": license_ref,
        "licenseUrl": license_url,
        "commercialUse": commercial,
        "redistribution": redistribution,
        "modification": modification,
        "source": source,
        "supportedLanguages": ["Arabic"] if arabic else [],
        "category": "historical",
        "copyright": info["copyright"],
        "designer": info["designer"],
    }


def main() -> None:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))

    # Variable-font name tables often report the default instance, such as
    # "Montserrat Thin". The official family name is the Google Fonts family name.
    rename = {}
    for font in catalog["fonts"]:
        if font.get("category") == "language" and font.get("requestedFamily"):
            rename[font["family"]] = font["requestedFamily"]
            font["family"] = font["requestedFamily"]
    for row in catalog["languageCoverage"] + catalog["languagesWithoutTwoVerifiedFonts"]:
        row["fonts"] = [rename.get(name, name) for name in row["fonts"]]

    # Flatten Qashib and record it.
    qashib_src = ASSETS / "fonts" / "historical" / "qashib" / "Qashib-2.00" / "Qashib.ttf"
    qashib_dst = ASSETS / "fonts" / "historical" / "qashib" / "Qashib.ttf"
    if qashib_src.exists():
        shutil.copy2(qashib_src, qashib_dst)
    qashib_license = ASSETS / "fonts" / "historical" / "qashib" / "LICENSE.txt"
    qashib_text = qashib_license.read_text(encoding="utf-8", errors="replace")
    if "AFFERO GENERAL PUBLIC LICENSE" not in qashib_text.upper():
        raise SystemExit("Qashib AGPL license was not verified")
    add_font(
        catalog,
        historical_record(
            "qashib",
            qashib_dst,
            qashib_license,
            "AGPL-3.0",
            "GNU Affero General Public License v3.0",
            "https://www.gnu.org/licenses/agpl-3.0.html",
            "https://github.com/aliftype/qashib",
            True,
            True,
            True,
        ),
    )

    dk = ASSETS / "fonts" / "historical" / "digitalkhatt"
    dk_fonts = [
        ("digitalkhatt-new-madina", dk / "DigitalKhattNewMadina-VF.ttf", dk / "licenses" / "New-Madina-OFL.txt"),
        ("digitalkhatt-old-madina", dk / "DigitalKhattOldMadina-VF.ttf", dk / "licenses" / "Old-Madina-OFL.txt"),
        ("digitalkhatt-indopak", dk / "DigitalKhattIndoPak-VF.ttf", dk / "licenses" / "IndoPak-OFL.txt"),
    ]
    for font_id, font_path, license_path in dk_fonts:
        classified = classify_license(license_path.read_text(encoding="utf-8"))
        if not classified or classified[0] != "OFL-1.1":
            raise SystemExit(f"DigitalKhatt license was not verified for {font_id}")
        add_font(
            catalog,
            historical_record(
                font_id,
                font_path,
                license_path,
                classified[0],
                classified[1],
                "https://openfontlicense.org",
                "https://github.com/DigitalKhatt/typesetting/releases/tag/fonts-v0.1.0",
                True,
                True,
                True,
            ),
        )

    # The earlier single Madina OTF is superseded by the official collection release.
    catalog["fonts"] = [
        font
        for font in catalog["fonts"]
        if not str(font.get("file", "")).endswith("historical/digitalkhatt-madina/madina.otf")
    ]
    catalog["excluded"] = [
        item
        for item in catalog["excluded"]
        if item["name"] not in {"qashib", "oldmadina", "indopak"}
    ]

    catalog["fonts"].sort(key=lambda font: (font["category"], font["family"], font.get("version", "")))
    CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    write_markdown(catalog)
    prune_unused(catalog)
    print("fonts", len(catalog["fonts"]))
    print("coverage", len(catalog["languageCoverage"]))


def prune_unused(catalog: dict) -> None:
    keep = {ROOT / font["file"] for font in catalog["fonts"]}
    keep.update(ROOT / font["licenseFile"] for font in catalog["fonts"] if font.get("licenseFile"))
    # Keep legacy compatibility files used by the package exports.
    for name in ("kufi.ttf", "naskh.ttf", "naskhBold.ttf"):
        keep.add(ASSETS / "fonts" / name)
    for path in (ASSETS / "fonts" / "languages").glob("*"):
        if path.is_dir():
            files = [item for item in path.rglob("*") if item.is_file()]
            if not any(item in keep for item in files):
                shutil.rmtree(path)
    old_madina = ASSETS / "fonts" / "historical" / "digitalkhatt-madina"
    if old_madina.exists():
        shutil.rmtree(old_madina)
    nested = ASSETS / "fonts" / "historical" / "qashib" / "Qashib-2.00"
    if nested.exists():
        shutil.rmtree(nested)
    for path in (ASSETS / "fonts" / "historical" / "digitalkhatt").rglob("*.woff2"):
        path.unlink()
    # Drop unused extracted Amiri weights that are not in the catalog.
    for path in (ASSETS / "fonts" / "historical" / "amiri").glob("*.ttf"):
        if path not in keep:
            path.unlink()


def yn(value) -> str:
    if value is True:
        return "Yes"
    if value is False:
        return "No"
    return str(value)


def write_markdown(catalog: dict) -> None:
    fonts = catalog["fonts"]
    lines = []
    lines.append("# Yakad Fonts")
    lines.append("")
    lines.append("## Disclaimer")
    lines.append("")
    lines.append(
        "Yakad Fonts does not guarantee the accuracy, correctness, or proper rendering of any font included in this package. This limitation applies in particular to Quranic text, Quranic verses, diacritics, and other religious or linguistic content."
    )
    lines.append("")
    lines.append(
        "Users are responsible for verifying the accuracy and suitability of every font for their intended use before relying on it in software, publications, worship materials, education, or any other context."
    )
    lines.append("")
    lines.append(
        "Users are solely responsible for complying with each font's license and usage restrictions. The license that governs a font is the original license supplied with that font. Yakad Fonts does not relicense, replace, or modify those terms."
    )
    lines.append("")
    lines.append("## Scope")
    lines.append("")
    lines.append(
        "This catalog records the fonts included in `@yakad/fonts`. Language coverage uses the Google Fonts language database. A language is listed as covered only when two included fonts contain every required character used for verification."
    )
    lines.append("")
    lines.append(
        "When a language record includes base exemplar characters, those characters are the verification set. When a language record has no base exemplars, the characters in its sample text are used instead. Languages with neither base exemplars nor sample text are listed separately because support cannot be verified."
    )
    lines.append("")
    lines.append(
        "The language list is the Google Fonts language catalog, not every language code in ISO 639. Languages outside that catalog are not claimed as covered."
    )
    lines.append("")
    lines.append("## License classes")
    lines.append("")
    lines.append("| License | Commercial use | Redistribution | Modification |")
    lines.append("| --- | --- | --- | --- |")
    lines.append("| SIL Open Font License 1.1 | Yes | Yes, with the license notice | Yes, under the OFL |")
    lines.append("| Apache License 2.0 | Yes | Yes, under the Apache terms | Yes, under the Apache terms |")
    lines.append("| GNU Affero General Public License v3.0 | Yes | Yes, under AGPL terms | Yes, under AGPL terms |")
    lines.append("| GNU General Public License | Yes | Yes, under GPL terms | Yes, under GPL terms |")
    lines.append("| King Fahd Complex EULA | Use is granted free of cost; the font software may not be sold | Unmodified copies may be distributed free of cost | No |")
    lines.append("")
    lines.append("## Saudi Arabian Quranic fonts")
    lines.append("")
    lines.append("Source: [King Fahd Glorious Quran Printing Complex](https://qurancomplex.gov.sa/fonts).")
    lines.append("")
    lines.append("Every file below was downloaded from the official Complex site. The license text was read from the font itself. These fonts are free of charge. They are not open-source fonts.")
    lines.append("")
    lines.append("| Font | Version | File |")
    lines.append("| --- | --- | --- |")
    for font in fonts:
        if font["category"] == "saudi-quran":
            lines.append(f"| {font['family']} | {font['version']} | `{font['file']}` |")
    lines.append("")
    lines.append("## Iranian Quranic fonts")
    lines.append("")
    lines.append("Noon is included because its official repository and font metadata both state the SIL Open Font License 1.1.")
    lines.append("")
    lines.append("| Font | Version | License | File |")
    lines.append("| --- | --- | --- | --- |")
    for font in fonts:
        if font["category"] == "iranian-quran":
            lines.append(f"| {font['family']} | {font['version']} | {font['licenseReference']} | `{font['file']}` |")
    lines.append("")
    lines.append("## Historical Arabic fonts")
    lines.append("")
    lines.append("| Font | Version | License | File |")
    lines.append("| --- | --- | --- | --- |")
    for font in fonts:
        if font["category"] == "historical":
            lines.append(f"| {font['family']} | {font['version']} | {font['licenseReference']} | `{font['file']}` |")
    lines.append("")
    lines.append("## Language coverage")
    lines.append("")
    lines.append(
        f"{len(catalog['languageCoverage'])} language records have two verified fonts. {len(catalog['languagesWithoutTwoVerifiedFonts'])} language records have fewer than two verified fonts. {len(catalog['languagesWithoutVerifiableExemplars'])} language records could not be verified."
    )
    lines.append("")
    lines.append("| Language | Script | Font 1 | Font 2 |")
    lines.append("| --- | --- | --- | --- |")
    for row in catalog["languageCoverage"]:
        lines.append(f"| {row['name']} | {row['script']} | {row['fonts'][0]} | {row['fonts'][1]} |")
    lines.append("")
    lines.append("## Languages with fewer than two verified fonts")
    lines.append("")
    lines.append("These languages are not given a second font by assumption. Only fonts that passed character verification are named.")
    lines.append("")
    lines.append("| Language | Script | Verified fonts |")
    lines.append("| --- | --- | --- |")
    for row in catalog["languagesWithoutTwoVerifiedFonts"]:
        named = ", ".join(row["fonts"]) if row["fonts"] else "None verified"
        lines.append(f"| {row['name']} | {row['script']} | {named} |")
    lines.append("")
    lines.append("## Languages whose support could not be verified")
    lines.append("")
    lines.append("These Google Fonts language records contain neither base exemplar characters nor sample text.")
    lines.append("")
    lines.append("| Language | Script |")
    lines.append("| --- | --- |")
    for row in catalog["languagesWithoutVerifiableExemplars"]:
        lines.append(f"| {row['name']} | {row['script']} |")
    lines.append("")
    lines.append("## Fonts not included")
    lines.append("")
    lines.append("These fonts were reviewed and left out because redistribution, commercial use, or the license itself could not be verified, or because the license forbids the use required for this package.")
    lines.append("")
    lines.append("| Font | Reason | Source |")
    lines.append("| --- | --- | --- |")
    for item in catalog["excluded"]:
        lines.append(f"| {item['name']} | {item['reason']} | {item['source']} |")
    lines.append("")
    lines.append("## Font license and metadata list")
    lines.append("")
    for font in fonts:
        languages = font.get("supportedLanguages") or []
        language_text = ", ".join(languages) if languages else "Not verified"
        license_ref = font.get("licenseReference") or font.get("licenseUrl") or "Unverified"
        if font.get("licenseUrl") and font.get("licenseType") == "KFGQPC-EULA":
            license_ref = font["licenseUrl"]
        lines.append(f"### {font['family']}")
        lines.append("")
        lines.append(f"- Font Name: {font['family']}")
        lines.append(f"- Supported Languages: {language_text}")
        lines.append(f"- Version: {font['version']}")
        lines.append(f"- License Type: {font['licenseType']}")
        lines.append(f"- License Reference: {license_ref}")
        lines.append(f"- Commercial use: {yn(font.get('commercialUse'))}")
        lines.append(f"- Redistribution: {yn(font.get('redistribution'))}")
        lines.append(f"- Modification: {yn(font.get('modification'))}")
        lines.append(f"- File: `{font['file']}`")
        lines.append(f"- Source: {font.get('source', '')}")
        lines.append("")

    text = "\n".join(lines)
    (ROOT / "FONTS.md").write_text(text, encoding="utf-8")
    docs = ROOT.parents[1] / "yakad-docs" / "content" / "fonts" / "catalog.md"
    docs.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
