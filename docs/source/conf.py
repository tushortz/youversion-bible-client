import os
import sys

sys.path.insert(0, os.path.abspath("../../"))

project = "YouVersion Bible Client"
copyright = "2018, Taiwo Kareem"
author = "Taiwo Kareem"
version = "1.0"
release = "1.0.1"

extensions = ["sphinx.ext.autodoc", "sphinx.ext.napoleon", "sphinx.ext.viewcode"]
master_doc = "index"
autodoc_member_order = "bysource"
html_theme = "sphinx_rtd_theme"
