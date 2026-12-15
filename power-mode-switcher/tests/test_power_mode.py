import unittest
from unittest.mock import patch

import power_mode as pm


class PlanSelectionTests(unittest.TestCase):
    def setUp(self):
        self.plans = [
            pm.PowerPlan(pm.BALANCED_GUID, "Balanced"),
            pm.PowerPlan(pm.POWER_SAVER_GUID, "Power saver"),
            pm.PowerPlan(pm.HIGH_PERFORMANCE_GUID, "High performance"),
            pm.PowerPlan("11111111-2222-3333-4444-555555555555", "Chris Titus Ultimate"),
        ]

    def test_balanced_selects_standard_plan(self):
        self.assertEqual(pm.choose_plan(self.plans, "balanced").guid, pm.BALANCED_GUID)

    def test_low_selects_power_saver(self):
        self.assertEqual(pm.choose_plan(self.plans, "low").guid, pm.POWER_SAVER_GUID)

    def test_performance_prefers_chris_titus_plan(self):
        self.assertEqual(pm.choose_plan(self.plans, "performance").name, "Chris Titus Ultimate")

    def test_performance_falls_back_to_high_performance(self):
        plans = [p for p in self.plans if "chris" not in p.name.casefold()]
        self.assertEqual(pm.choose_plan(plans, "performance").guid, pm.HIGH_PERFORMANCE_GUID)

    def test_missing_plan_returns_none(self):
        self.assertIsNone(pm.choose_plan([], "low"))

    def test_unknown_mode_rejected(self):
        with self.assertRaises(ValueError):
            pm.choose_plan(self.plans, "turbo")


class PowerCfgParsingTests(unittest.TestCase):
    @patch("power_mode.run_powercfg")
    def test_list_parser_handles_active_marker(self, mocked):
        mocked.return_value = (
            "Power Scheme GUID: 381b4222-f694-41f0-9685-ff5bb260df2e  (Balanced) *\n"
            "Power Scheme GUID: a1841308-3541-4fab-bc81-f71556f20b4a  (Power saver)\n"
        )
        self.assertEqual([p.name for p in pm.get_power_plans()], ["Balanced", "Power saver"])

    @patch("power_mode.run_powercfg")
    def test_active_guid_parser(self, mocked):
        mocked.return_value = "Power Scheme GUID: 381b4222-f694-41f0-9685-ff5bb260df2e  (Balanced)"
        self.assertEqual(pm.get_active_guid(), pm.BALANCED_GUID)


if __name__ == "__main__":
    unittest.main(verbosity=2)
