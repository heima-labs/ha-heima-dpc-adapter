import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from custom_components.heima_pc_adapter.coordinator import aggregate_alert_level
from custom_components.heima_pc_adapter.const import ALL_PHENOMENA


class TestAggregateAlertLevel:
    def _attrs(self, **overrides) -> dict:
        base = {p: "Verde" for p in ALL_PHENOMENA}
        base.update(overrides)
        return base

    def test_all_verde_returns_zero(self):
        level, phenomena = aggregate_alert_level(self._attrs(), ALL_PHENOMENA)
        assert level == 0
        assert phenomena == []

    def test_single_giallo_returns_one(self):
        level, phenomena = aggregate_alert_level(
            self._attrs(temporali="Giallo"), ALL_PHENOMENA
        )
        assert level == 1
        assert phenomena == ["temporali"]

    def test_max_wins_over_lower(self):
        attrs = self._attrs(temporali="Giallo", vento="Arancione", idrogeologico="Rosso")
        level, phenomena = aggregate_alert_level(attrs, ALL_PHENOMENA)
        assert level == 3
        assert phenomena == ["idrogeologico"]

    def test_two_phenomena_at_max_both_returned(self):
        attrs = self._attrs(temporali="Rosso", vento="Rosso")
        level, phenomena = aggregate_alert_level(attrs, ALL_PHENOMENA)
        assert level == 3
        assert sorted(phenomena) == ["temporali", "vento"]

    def test_non_disponibile_ignored(self):
        attrs = self._attrs(mare="Non Disponibile", valanghe="Non Disponibile")
        level, phenomena = aggregate_alert_level(attrs, ALL_PHENOMENA)
        assert level == 0

    def test_subset_excludes_unlisted_phenomena(self):
        # Arancione on vento but vento not in subset → should not affect level
        attrs = self._attrs(vento="Arancione", temporali="Giallo")
        level, phenomena = aggregate_alert_level(attrs, ["temporali", "idrogeologico"])
        assert level == 1
        assert phenomena == ["temporali"]

    def test_empty_subset_returns_none(self):
        level, phenomena = aggregate_alert_level(self._attrs(), [])
        assert level is None
        assert phenomena == []

    def test_all_non_disponibile_returns_none(self):
        attrs = {p: "Non Disponibile" for p in ALL_PHENOMENA}
        level, phenomena = aggregate_alert_level(attrs, ALL_PHENOMENA)
        assert level is None
        assert phenomena == []

    def test_missing_attribute_ignored_silently(self):
        # phenomenon in subset but not present in attributes at all
        level, phenomena = aggregate_alert_level(
            {"temporali": "Giallo"}, ["temporali", "vento"]
        )
        assert level == 1
        assert phenomena == ["temporali"]

    def test_phenomena_sorted_alphabetically(self):
        attrs = self._attrs(vento="Rosso", temporali="Rosso", idrogeologico="Rosso")
        _, phenomena = aggregate_alert_level(attrs, ALL_PHENOMENA)
        assert phenomena == sorted(phenomena)
