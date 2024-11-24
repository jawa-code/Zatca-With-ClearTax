from setuptools import setup, find_packages

with open("requirements.txt") as f:
	install_requires = f.read().strip().split("\n")

# get version from __version__ variable in zatca_with_cleartax/__init__.py
from zatca_with_cleartax import __version__ as version

setup(
	name="zatca_with_cleartax",
	version=version,
	description="This app used to integeration with zatca using cleartax portal and api\'s",
	author="Jawahr",
	author_email="support@jawahr.com",
	packages=find_packages(),
	zip_safe=False,
	include_package_data=True,
	install_requires=install_requires
)
