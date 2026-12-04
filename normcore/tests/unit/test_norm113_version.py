"""NORM-113: quy ước phiên bản app và CHANGELOG (TD mục 3, tiêu chí 1, 2)."""

import itertools
import re
from pathlib import Path

import normcore

ROOT = Path(__file__).resolve().parents[3]


def _changelog():
	return (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def test_version_semver():
	assert re.match(r"^\d+\.\d+\.\d+$", normcore.__version__)


def test_changelog_muc_dau_trung_version():
	versions = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", _changelog(), flags=re.M)
	assert versions, "CHANGELOG.md thiếu mục phiên bản"
	assert versions[0] == normcore.__version__


def test_changelog_muc_0_1_0_nhac_norm113():
	m = re.search(r"^## \[0\.1\.0\].*?(?=^## \[|\Z)", _changelog(), flags=re.M | re.S)
	assert m and "NORM-113" in m.group(0)


def test_changelog_giam_dan_nghiem_ngat():
	versions = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", _changelog(), flags=re.M)
	keys = [tuple(map(int, v.split("."))) for v in versions]
	assert all(a > b for a, b in itertools.pairwise(keys)), versions
