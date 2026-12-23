import os, sys
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from footage import allowed
REV = ["Videos from YouTube", "Files from external sources with reviewed licenses"]

@pytest.mark.parametrize("lic,cats", [("CC BY 3.0", REV), ("CC BY 4.0", []), ("CC0", []), ("Public domain", [])])
def test_ok(lic, cats): assert allowed(lic, cats) is None

@pytest.mark.parametrize("lic,cats", [("CC BY-SA 4.0", []), ("CC BY-NC 3.0", []), ("CC BY-ND 4.0", []), ("Fair use", []), ("", []), (None, []),
    ("CC BY 3.0", ["Videos from YouTube"]), ("Public domain", ["License review needed (video)"]), ("CC BY 3.0", REV + ["Deletion requests December 2026"])])
def test_refused(lic, cats): assert allowed(lic, cats)
