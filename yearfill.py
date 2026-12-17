# -*- coding: utf-8 -*-
"""Append a missing publication year to a PDF filename.

The year is read from the issue masthead on the first two pages. File
creation time, 收稿日期 / Received, and "available online" dates are not
used. An existing Chinese title is left as it is.
"""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime

import pdfplumber

MIN_YEAR = 1980
MAX_YEAR = datetime.now().year + 1
ACCEPT_SCORE = 80

_MONTH = (
    r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|"
    r"Nov(?:ember)?|Dec(?:ember)?"
)

_IGNORE_LINE = re.compile(
    r"收稿|收稿日期|修回|修订日期|接受|录用|网络版发表|"
    r"Received|Revised|Accepted|Available\s+online|Published\s+online",
    re.IGNORECASE,
)

_YEAR_TOKEN = re.compile(r"(?<!\d)(?:19|20)\d{2}(?!\d)")
_PLACEHOLDER = re.compile(r"20XX", re.IGNORECASE)

# (reason, score, pattern). The publication year is always group 1.
# Structural patterns may see the first two pages. Loose patterns only
# see the top of each page, so a reference list cannot outvote the masthead.
_STRUCTURAL = [
    ("文章编号", 100, re.compile(r"文章编号\s*:\s*[\d\-]{6,}\s*\(\s*((?:19|20)\d{2})\s*\)")),
    ("期刊刊头", 100, re.compile(r"《[^》\n]{2,40}》\s*((?:19|20)\d{2})\s*年")),
    ("出版年卷", 100, re.compile(r"((?:19|20)\d{2})\s*年\s*第\s*\d+\s*卷")),
    (
        "卷期年份",
        100,
        re.compile(r"第\s*\d+\s*卷\s*第\s*\d+\s*期[\s\S]{0,80}?((?:19|20)\d{2})"),
    ),
    (
        "引用格式",
        100,
        re.compile(r"(?:科学通报|Chin\s*Sci\s*Bull)\s*,\s*((?:19|20)\d{2})\s*,", re.I),
    ),
    (
        "中文刊名",
        100,
        re.compile(r"[\u4e00-\u9fff]{2,16}\s*,?\s*((?:19|20)\d{2})\s*,\s*\d+\s*\("),
    ),
    (
        "出版日期",
        96,
        re.compile(rf"Published\s*:\s*\d{{1,2}}\s*(?:{_MONTH})\s*((?:19|20)\d{{2}})", re.I),
    ),
    (
        "Cite This",
        95,
        re.compile(rf"Cite\s*This\s*:[\s\S]{{0,80}}?((?:19|20)\d{{2}})", re.I),
    ),
    (
        "英文卷期",
        90,
        re.compile(r"Vol\.?\s*\d+\s+No\.?\s*\d+[\s\S]{0,60}?((?:19|20)\d{2})", re.I),
    ),
    ("答辩日期", 90, re.compile(r"答辩日期\s*:\s*((?:19|20)\d{2})\s*年")),
]

_HEADER = [
    ("出版年月", 95, re.compile(r"((?:19|20)\d{2})\s*年\s*\d{1,2}\s*月")),
    (
        "英文刊期",
        92,
        re.compile(r"((?:19|20)\d{2})\s*,\s*\d+\s*\(\s*\d+"),
    ),
    (
        "卷号刊期",
        90,
        re.compile(r"(?<!\d)\d{2,4}\s*\(\s*((?:19|20)\d{2})\s*\)"),
    ),
    (
        "期刊页眉",
        88,
        re.compile(r"[A-Za-z]{5,}((?:19|20)\d{2})\s*,\s*\d+"),
    ),
    (
        "英文日期",
        85,
        re.compile(
            r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
            r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|"
            r"Nov(?:ember)?|Dec(?:ember)?)\.?\s+\d{1,2},?\s*((?:19|20)\d{2})",
            re.I,
        ),
    ),
    (
        "英文月份",
        85,
        re.compile(
            r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
            r"Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|"
            r"Nov(?:ember)?|Dec(?:ember)?)\.?\s+((?:19|20)\d{2})\b",
            re.I,
        ),
    ),
    (
        "DOI刊期",
        85,
        re.compile(r"j\.issn\.[\d\-]+\.((?:19|20)\d{2})\.\d{1,2}", re.I),
    ),
    ("期号", 90, re.compile(r"NO\.?\s*0?\d{1,3}\s+((?:19|20)\d{2})", re.I)),
]

_HEADER_CHARS = 1600
_FOOTER_CHARS = 500


@dataclass(frozen=True)
class YearChoice:
    year: int | None
    reason: str


def normalize_text(text: str) -> str:
    """Fold fullwidth letters, digits and punctuation used by some CNKI scans."""
    return unicodedata.normalize("NFKC", text or "")


def filename_has_year(name: str) -> bool:
    """True when a publication year is its own token, not inside a DOI or id."""
    stem = _PLACEHOLDER.sub("", os.path.splitext(name)[0])
    return _YEAR_TOKEN.search(stem) is not None


def propose_new_name(filename: str, year: int) -> str:
    stem, ext = os.path.splitext(filename)
    if _PLACEHOLDER.search(stem):
        stem = _PLACEHOLDER.sub(str(year), stem, count=1)
        return stem + ext
    return stem.rstrip() + f" {year}" + ext


def _kept_lines(text: str) -> str:
    kept = []
    for line in normalize_text(text).splitlines():
        if _IGNORE_LINE.search(line):
            continue
        stripped = line.strip()
        if stripped:
            kept.append(stripped)
    return "\n".join(kept)


def _in_range(year: int) -> bool:
    return MIN_YEAR <= year <= MAX_YEAR


def _collect(text: str, patterns, votes: dict[int, tuple[int, str]]) -> None:
    for reason, score, pattern in patterns:
        for match in pattern.finditer(text):
            year = int(match.group(1))
            if not _in_range(year):
                continue
            previous = votes.get(year)
            if previous is None or score > previous[0]:
                votes[year] = (score, reason)


def pick_year(pages: list[str]) -> YearChoice:
    """Choose one publication year from the text of the first pages."""
    kept = [_kept_lines(page) for page in pages[:2]]
    if not any(kept):
        return YearChoice(None, "正文没有可提取的文字")

    structural = "\n".join(kept)
    header_parts = []
    for page in kept:
        if len(page) <= _HEADER_CHARS + _FOOTER_CHARS:
            header_parts.append(page)
        else:
            header_parts.append(page[:_HEADER_CHARS] + "\n" + page[-_FOOTER_CHARS:])
    header = "\n".join(header_parts)
    votes: dict[int, tuple[int, str]] = {}
    _collect(structural, _STRUCTURAL, votes)
    _collect(header, _HEADER, votes)

    ranked = sorted(((score, year, reason) for year, (score, reason) in votes.items()), reverse=True)
    ranked = [item for item in ranked if item[0] >= ACCEPT_SCORE]
    if not ranked:
        return YearChoice(None, "没有读到出版年份")

    top_score, top_year, top_reason = ranked[0]
    tied = [item for item in ranked if item[0] == top_score and item[1] != top_year]
    if tied:
        years = "、".join(str(item[1]) for item in [(top_score, top_year, top_reason), *tied])
        return YearChoice(None, f"出版年份有多个可能（{years}）")
    return YearChoice(top_year, top_reason)


def extract_publication_year(path: str) -> YearChoice:
    try:
        with pdfplumber.open(path) as pdf:
            pages = []
            for page in pdf.pages[:2]:
                pages.append(page.extract_text() or "")
    except Exception as exc:
        return YearChoice(None, f"无法读取 PDF（{exc.__class__.__name__}）")
    return pick_year(pages)


@dataclass
class FillResult:
    renamed: list[tuple[str, str, str]]
    skipped: list[tuple[str, str]]
    missed: list[tuple[str, str]]


def fill_missing_years(folder: str, dry_run: bool = False) -> FillResult:
    """Append a year to PDFs in this folder only. Subfolders are left alone."""
    result = FillResult([], [], [])
    names = sorted(
        name
        for name in os.listdir(folder)
        if os.path.isfile(os.path.join(folder, name)) and name.lower().endswith(".pdf")
    )
    for name in names:
        if filename_has_year(name):
            result.skipped.append((name, "文件名已有年份"))
            continue
        choice = extract_publication_year(os.path.join(folder, name))
        if choice.year is None:
            result.missed.append((name, choice.reason))
            continue
        new_name = propose_new_name(name, choice.year)
        if new_name == name:
            result.skipped.append((name, "文件名已有年份"))
            continue
        destination = os.path.join(folder, new_name)
        if os.path.exists(destination):
            result.missed.append((name, f"已有同名文件 {new_name}"))
            continue
        if not dry_run:
            os.rename(os.path.join(folder, name), destination)
        result.renamed.append((name, new_name, choice.reason))
    return result
