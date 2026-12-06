import unittest

from seance import indexer_classes_par_seance


class TestIndexerClassesParSeance(unittest.TestCase):
    def test_associe_plusieurs_classes_a_une_seance(self):
        associations = [
            {"seance_id": 12, "classe": "ME28"},
            {"seance_id": 12, "classe": "EE28"},
            {"seance_id": 13, "classe": "CS27"},
        ]

        self.assertEqual(
            indexer_classes_par_seance(associations),
            {12: {"ME28", "EE28"}, 13: {"CS27"}},
        )


if __name__ == "__main__":
    unittest.main()
