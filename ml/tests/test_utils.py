"""
Tests unitaires pour les modules utilitaires.
"""
import unittest
from src.utils.synonyms import fuzzy_match, match_skills_with_fuzzy
from src.utils.weighting import SkillWeighting, create_critical_skills_weighting


class TestSynonyms(unittest.TestCase):
    
    def test_fuzzy_match_exact(self):
        """Test le fuzzy matching avec correspondance exacte."""
        self.assertTrue(fuzzy_match("python", "python"))
    
    def test_fuzzy_match_similar(self):
        """Test le fuzzy matching avec compétences similaires."""
        self.assertTrue(fuzzy_match("javascript", "js", threshold=0.7))
    
    def test_fuzzy_match_different(self):
        """Test le fuzzy matching avec compétences différentes."""
        self.assertFalse(fuzzy_match("python", "java", threshold=0.8))


class TestWeighting(unittest.TestCase):
    
    def test_skill_weighting_default(self):
        """Test la pondération par défaut."""
        weighting = SkillWeighting()
        self.assertEqual(weighting.get_weight("python"), 1.0)
    
    def test_skill_weighting_custom(self):
        """Test la pondération personnalisée."""
        weighting = SkillWeighting()
        weighting.set_weight("python", 2.0)
        self.assertEqual(weighting.get_weight("python"), 2.0)
    
    def test_critical_skills_weighting(self):
        """Test la pondération avec compétences critiques."""
        critical = ["python", "sql"]
        weighting = create_critical_skills_weighting(critical, critical_weight=2.0)
        
        self.assertEqual(weighting.get_weight("python"), 2.0)
        self.assertEqual(weighting.get_weight("sql"), 2.0)
        self.assertEqual(weighting.get_weight("javascript"), 1.0)
    
    def test_calculate_weighted_score(self):
        """Test le calcul du score pondéré."""
        weighting = SkillWeighting()
        weighting.set_weight("python", 2.0)
        weighting.set_weight("sql", 1.0)
        
        matched = ["python"]
        total = ["python", "sql"]
        
        score = weighting.calculate_weighted_score(matched, total)
        
        # python (2.0) / (python 2.0 + sql 1.0) = 2/3 ≈ 0.67
        self.assertAlmostEqual(score, 2.0/3.0, places=2)


if __name__ == '__main__':
    unittest.main()

