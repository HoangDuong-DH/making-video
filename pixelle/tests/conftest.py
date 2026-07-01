import pathlib
import sys

# make `import pixelle_video...` resolvable even without an editable install
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
