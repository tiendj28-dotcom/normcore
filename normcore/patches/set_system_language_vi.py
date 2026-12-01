"""NORM-99 (H-04): đặt System Settings.language = vi. Chạy một lần mỗi site; quản trị đổi lại thì không bị ghi đè."""

from normcore.core import site_locale


def execute():
	print("NORM-99:", site_locale.ensure_site_language())
