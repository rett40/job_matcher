"""
Tests unitaires pour le module matcher.
"""
import unittest
from src.matching.matcher import (
    match_skills,
    match_education,
    match_experience,
    compute_match
)


class TestMatcher(unittest.TestCase):
    
    def test_match_skills_exact(self):
        """Test le matching exact des compétences."""
        cv_skills = ["python", "javascript", "react"]
        job_skills = ["python", "javascript", "sql"]
        
        result = match_skills(cv_skills, job_skills, use_fuzzy=False)
        
        self.assertEqual(len(result['matched_skills']), 2)
        self.assertIn("python", result['matched_skills'])
        self.assertIn("javascript", result['matched_skills'])
        self.assertIn("sql", result['missing_skills'])
    
    def test_match_education(self):
        """Test le matching de l'éducation."""
        cv_education = {
            'degrees': ['Master', 'Computer Science'],
            'institutions': ['University of Paris']
        }
        job_education = {
            'required_degrees': ['Master'],
            'minimum_level': 'master'
        }
        
        result = match_education(cv_education, job_education)
        
        self.assertTrue(result['match'])
        self.assertGreater(result['score'], 0.5)
    
    def test_match_experience_sufficient(self):
        """Test le matching de l'expérience (suffisante)."""
        result = match_experience(5, 3)
        
        self.assertTrue(result['match'])
        self.assertGreaterEqual(result['score'], 1.0)
    
    def test_match_experience_insufficient(self):
        """Test le matching de l'expérience (insuffisante)."""
        result = match_experience(2, 5)
        
        self.assertFalse(result['match'])
        self.assertLess(result['score'], 1.0)
    
    def test_compute_match_complete(self):
        """Test le calcul complet du matching."""
        cv_data = {
            'hard_skills': ['python', 'javascript', 'react'],
            'soft_skills': ['communication', 'leadership'],
            'education': {
                'degrees': ['Master'],
                'institutions': ['University']
            },
            'experience': {
                'total_years': 5
            },
            'total_experience_years': 5
        }
        
        job_requirements = {
            'hard_skills': ['python', 'javascript', 'sql'],
            'education': {
                'required_degrees': ['Master'],
                'minimum_level': 'master'
            },
            'min_experience_years': 3
        }
        
        result = compute_match(cv_data, job_requirements)
        
        self.assertIn('match_score', result)
        self.assertIn('matched_skills', result)
        self.assertIn('missing_skills', result)
        self.assertIn('analysis', result)
        self.assertGreater(result['match_score'], 0)
        self.assertLessEqual(result['match_score'], 100)


if __name__ == '__main__':
    unittest.main()

