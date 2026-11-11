import json
import pytest
from draftiq.data import load_heroes




def test_load_heroes(tmp_path):
    od_path = tmp_path / "od.json"

    od_path.write_text(json.dumps([{"id": 1, "localized_name": "Anti-Mage"}]))

    meta_path = tmp_path / "meta.json"
    meta_path.write_text(json.dumps([{"id": 999, "positions": [1], "aliases": ["am"]}]))

    with pytest.raises(ValueError):
        load_heroes(od_path, meta_path)

def test_name_added_as_aliases(tmp_path):
    od_path = tmp_path / "od.json"
    od_path.write_text(json.dumps([{"id": 1, "localized_name": "Anti-Mage"}]))

    meta_path = tmp_path / "meta.json"
    meta_path.write_text(json.dumps([{"id": 1, "positions": [1], "aliases": ["am"]}]))

    heroes = load_heroes(od_path, meta_path)
    assert "anti-mage" in heroes[1].aliases
