"""NORM-98: đặt định dạng số, tiền, ngày theo Việt Nam cho site đang chạy."""

from normcore.core import locale_vn


def execute():
	locale_vn.apply()
