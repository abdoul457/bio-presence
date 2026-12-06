import unittest
from datetime import datetime, timedelta

from regles import (
    LIMITE_PRESENT,
    LIMITE_RETARD,
    OUVERTURE_AVANT,
    calculer_statut,
    calculer_taux_presence,
    generer_csv,
    statut_sans_pointage,
)


class TestCalculerStatut(unittest.TestCase):
    def test_limites_horaires(self):
        debut = datetime(2026, 12, 5, 8, 0)
        cas = (
            (-31, None),
            (-OUVERTURE_AVANT, "Présent"),
            (LIMITE_PRESENT, "Présent"),
            (LIMITE_PRESENT + 1, "Retard"),
            (LIMITE_RETARD, "Retard"),
            (LIMITE_RETARD + 1, None),
        )
        for ecart, attendu in cas:
            with self.subTest(ecart_minutes=ecart):
                pointage = debut + timedelta(minutes=ecart)
                self.assertEqual(calculer_statut(debut, pointage), attendu)

    def test_absence_apres_la_fin_du_delai(self):
        fin_delai = datetime(2026, 12, 5, 9, 0)
        self.assertEqual(statut_sans_pointage(fin_delai, fin_delai), "Non pointé")
        self.assertEqual(
            statut_sans_pointage(fin_delai, fin_delai + timedelta(seconds=1)),
            "Absent",
        )

    def test_taux_zero_si_aucun_inscrit(self):
        self.assertEqual(calculer_taux_presence(0, 0, 0), 0.0)
        self.assertEqual(calculer_taux_presence(2, 1, 10), 30.0)

    def test_csv_excel_utilise_point_virgule_et_utf8_sig(self):
        resultat = generer_csv(
            [{"Nom": "Kaboré", "Statut": "Présent"}],
            ["Nom", "Statut"],
        )
        self.assertTrue(resultat.startswith(b"\xef\xbb\xbf"))
        contenu = resultat.decode("utf-8-sig")
        self.assertIn("Nom;Statut", contenu)
        self.assertIn("Kaboré;Présent", contenu)


if __name__ == "__main__":
    unittest.main()
