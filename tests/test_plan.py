import unittest
from main import plan

class PlanTests(unittest.TestCase):
    def test_filters_and_space(self):
        item = dict(id="a", language="pt-BR", family_safe=True, free=True, download_authorized=True, size_bytes=10)
        self.assertEqual(plan([item, item], 20, 10), [item])
        self.assertEqual(plan([item], 19, 10), [])
        self.assertEqual(plan([dict(item, family_safe=False)], 20, 10), [])

if __name__ == "__main__":
    unittest.main()
