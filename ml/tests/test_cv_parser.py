"""
Tests unitaires pour le module cv_parser.
"""
import unittest
from src.nlp.cv_parser import (
    extract_hard_skills,
    extract_soft_skills,
    extract_education,
    extract_experience,
    parse_cv
)


class TestCVParser(unittest.TestCase):
    
    def test_extract_hard_skills(self):
        """Test l'extraction des hard skills."""
        text = "I have experience with Python, JavaScript, and React. I also know SQL and Docker."
        skills = extract_hard_skills(text)
        
        self.assertIn("python", skills)
        self.assertIn("javascript", skills)
        self.assertIn("react", skills)
        self.assertIn("sql", skills)
        self.assertIn("docker", skills)
    
    def test_extract_soft_skills(self):
        """Test l'extraction des soft skills."""
        text = "I have strong communication and leadership skills. I'm also good at teamwork."
        skills = extract_soft_skills(text)
        
        self.assertIn("communication", skills)
        self.assertIn("leadership", skills)
        self.assertIn("teamwork", skills)
    
    def test_extract_education(self):
        """Test l'extraction de l'éducation."""
        text = "Master in Computer Science from University of Paris, 2015-2017"
        education = extract_education(text)
        
        self.assertIn("Master", education['degrees'])
        self.assertTrue(len(education['years']) > 0)
    
    def test_extract_experience(self):
        """Test l'extraction de l'expérience."""
        text = "Software Engineer at Google (2018-2022). Senior Developer at Microsoft (2022-present)"
        experience = extract_experience(text)
        
        self.assertTrue(experience['total_years'] > 0)
        self.assertTrue(len(experience['positions']) > 0)
    
    def test_parse_cv_complete(self):
        """Test le parsing complet d'un CV."""
        text = """
        John Doe
        Software Engineer
        
        Skills: Python, JavaScript, React, SQL
        Experience: 5 years as a developer
        Education: Master in Computer Science (2015-2017)
        """
        
        cv_data = parse_cv(text)
        
        self.assertIn('hard_skills', cv_data)
        self.assertIn('soft_skills', cv_data)
        self.assertIn('education', cv_data)
        self.assertIn('experience', cv_data)
        self.assertIn('total_experience_years', cv_data)


if __name__ == '__main__':
    unittest.main()

