"""Lets every test import companion/bookdata.py and the chapter packages by name."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
