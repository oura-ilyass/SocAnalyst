"""Join the 4 team notebooks and the shared code into one final report notebook.

Run it from this folder: python merge_notebooks.py
"""
import uuid
import nbformat

parts = ["01_ilyasse_eda_level1.ipynb", "02_ilyass_level2.ipynb", "03_mohamed_level3.ipynb", "04_ilyasse_summary.ipynb"]
IMPORT = "from soc_common import *   # data, preprocessing, evaluate(), shared model settings"

# Sentences that depend on the separate files or on one computer's run
FIXES = {
    "All shared code (imports, data loading, preprocessing pipeline, `evaluate()` helper and model settings) is in **`soc_common.py`**, so every team member's notebook starts from the same data.":
        "The next cell contains all the shared code: imports, data loading, preprocessing pipeline, `evaluate()` helper and model settings. Every part below uses it.",
    "# The preprocessing pipeline is defined in soc_common.py (section 4 code). Quick check:":
        "# The preprocessing pipeline is defined in the shared code (section 1). Quick check:",
    "XGBoost trains about 3 times faster (4.9 s vs. 16.4 s)": "XGBoost trains faster",
    "Random Forest also became slower (33 s vs. 16 s)": "Random Forest also became slower",
    "but it flagged 26.5% of normal connections": "but it flagged about 27% of normal connections",
}

shared = open("soc_common.py", encoding="utf-8").read().split('"""', 2)[2].strip()  # code without the docstring
shared = shared.replace("../data/", "data/")  # the final notebook is next to data/

cells, used = [], set()
for n, path in enumerate(parts):
    nb = nbformat.read(path, as_version=4)
    if n == 0:
        final = nb
    for c in nb.cells:
        for old, new in FIXES.items():
            if old in c.source:
                c.source = c.source.replace(old, new)
                used.add(old)
        if c.cell_type == "code":
            c.outputs, c.execution_count = [], None
            if IMPORT in c.source:
                if n == 0:
                    cells.append(nbformat.v4.new_code_cell(shared))
                    c.source = c.source.replace(IMPORT, "").strip()
                else:
                    # each part starts with an empty list, so no model is counted twice in the summary
                    c.source = c.source.replace(IMPORT, "results.clear()   # start this part with an empty results list")
        cells.append(c)

missing = set(FIXES) - used
assert not missing, f"Text not found: {missing}"
assert not any("soc_common" in c.source for c in cells), "The final notebook must not need soc_common.py"

final.cells = cells
for c in final.cells:
    c["id"] = uuid.uuid4().hex[:8]
nbformat.write(final, "../UNSW_NB15_Intrusion_Detection.ipynb")
print(f"Wrote UNSW_NB15_Intrusion_Detection.ipynb with {len(final.cells)} cells")
