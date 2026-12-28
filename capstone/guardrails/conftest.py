# CI runs `pytest` from inside this folder; put the capstone root on sys.path
# so `import charter`, `import labs_path` and `from corpus import ...` resolve.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
