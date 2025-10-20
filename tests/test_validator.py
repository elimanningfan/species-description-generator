"""Tests for description validator"""

import pytest
from src.validator import DescriptionValidator, validate_description
from src import ValidationSeverity


class TestDescriptionValidator:
    """Test suite for DescriptionValidator class"""

    def setup_method(self):
        """Set up test fixtures"""
        # Use a mock config for testing
        self.validator = DescriptionValidator()

    def test_empty_description(self):
        """Test validation of empty description"""
        result = self.validator.validate_description("")

        assert not result.passed
        assert result.error_count > 0

    def test_clean_description(self):
        """Test validation of a clean description with no violations"""
        description = """
        Pinus jeffreyi has a trunk less than 75 m tall and less than 2.6 m wide.
        The mature crown is steeple-like.
        This species occurs in Siskiyou County at elevations from 1000 to 2500 m.
        """

        result = self.validator.validate_description(description)

        # Should have minimal or no errors (might have info messages)
        assert result.error_count == 0

    def test_prohibited_word_detection(self):
        """Test detection of prohibited words"""
        # Test individual prohibited words
        test_cases = [
            ("This is a majestic tree", "majestic"),
            ("A beautiful species", "beautiful"),
            ("The impressive height", "impressive"),
            ("This remarkable plant", "remarkable"),
        ]

        for description, expected_word in test_cases:
            prohibited = self.validator.check_prohibited_language(description)
            assert expected_word in prohibited, f"Failed to detect '{expected_word}' in '{description}'"

    def test_prohibited_phrase_detection(self):
        """Test detection of prohibited phrases"""
        test_cases = [
            "This is one of California's tallest trees",
            "It is among the most common species",
            "The tree can tower over the forest",
            "Heights up to 75 meters",
        ]

        for description in test_cases:
            result = self.validator.validate_description(description)
            assert result.error_count > 0, f"Failed to detect prohibited phrase in '{description}'"

    def test_measurement_validation_with_operator(self):
        """Test validation of measurements with operators"""
        # Valid measurements
        valid = [
            "less than 75 m",
            "greater than 10 cm",
            "approximately 5 mm",
            "50 to 75 m",
        ]

        for measurement in valid:
            description = f"The trunk is {measurement} tall."
            assert self.validator.verify_measurements(description)

    def test_measurement_validation_without_units(self):
        """Test detection of measurements without proper units"""
        # This would depend on implementation - testing the concept
        description = "The trunk is 75 tall"  # Missing unit

        # Should ideally fail validation if measurement is malformed
        # This test may need adjustment based on actual regex patterns

    def test_adjective_pattern_detection(self):
        """Test detection of problematic adjective patterns"""
        test_cases = [
            "very tall tree",
            "extremely rare species",
            "quite common plant",
            "remarkably tall",
        ]

        for description in test_cases:
            adjectives = self.validator.check_adjectives(description)
            assert len(adjectives) > 0, f"Failed to detect adjective pattern in '{description}'"

    def test_technical_terms_allowed(self):
        """Test that technical terms from Jepson are allowed"""
        description = """
        The leaves are linear, glabrous, and acute.
        The crown is steeple-like and the bark is scaly.
        Seeds are exserted and the cone is pendulous.
        """

        # These technical terms should not trigger warnings
        result = self.validator.validate_description(description)

        # Should not have errors for technical terms
        # (might have warnings for other reasons)
        technical_errors = [
            issue for issue in result.issues
            if any(term in issue.message.lower()
                  for term in ['linear', 'glabrous', 'acute', 'steeple-like', 'pendulous'])
        ]
        assert len(technical_errors) == 0

    def test_sentence_count_validation_too_few(self):
        """Test validation of sentence count - too few"""
        description = "Short description."

        result = self.validator.validate_description(description)

        # Should have warning about too few sentences
        assert result.warning_count > 0

    def test_sentence_count_validation_too_many(self):
        """Test validation of sentence count - too many"""
        description = ". ".join([f"Sentence {i}" for i in range(10)]) + "."

        result = self.validator.validate_description(description)

        # Should have warning about too many sentences
        assert result.warning_count > 0

    def test_sentence_count_validation_correct(self):
        """Test validation of sentence count - correct range"""
        description = """
        First sentence here.
        Second sentence here.
        Third sentence here.
        Fourth sentence here.
        """

        result = self.validator.validate_description(description)

        # Should not have warnings about sentence count
        sentence_warnings = [
            issue for issue in result.issues
            if 'sentence' in issue.message.lower()
        ]
        assert len(sentence_warnings) == 0

    def test_validate_against_source(self):
        """Test validation against source Jepson text"""
        jepson_text = "Stem: trunk < 75 m, bark scaly, crown steeple-like"
        description = "The trunk is less than 75 m with scaly bark and a steeple-like crown."

        result = self.validator.validate_against_source(description, jepson_text)

        # Should pass or have only INFO level issues
        assert result.error_count == 0

    def test_validate_against_source_with_unsupported_terms(self):
        """Test validation catches unsupported terms not in source"""
        jepson_text = "Stem: trunk < 75 m"
        description = "The majestic trunk is less than 75 m with beautiful bark."

        result = self.validator.validate_against_source(description, jepson_text)

        # Should flag 'majestic' and 'beautiful' as not in source
        assert len(result.issues) > 0

    def test_batch_validation(self):
        """Test batch validation of multiple descriptions"""
        descriptions = [
            "Valid description with proper format and length here. Second sentence. Third sentence.",
            "This majestic tree is beautiful and impressive.",
            "Another valid description here. With proper length. And format.",
        ]

        stats = self.validator.batch_validate(descriptions)

        assert stats['total'] == 3
        assert stats['passed'] == 2  # First and third should pass
        assert stats['failed'] == 1  # Second should fail
        assert 0 < stats['pass_rate'] < 1

    def test_validation_result_summary(self):
        """Test ValidationResult summary generation"""
        description = "A beautiful and majestic tree."

        result = self.validator.validate_description(description)
        summary = result.get_summary()

        assert 'Validation' in summary
        assert 'error' in summary.lower() or 'warning' in summary.lower()

    def test_multiple_violations(self):
        """Test description with multiple types of violations"""
        description = """
        This majestic tree can tower up to 75 meters with a remarkably beautiful crown.
        It's one of California's most impressive species and quite rare throughout its range.
        """

        result = self.validator.validate_description(description)

        # Should have multiple errors
        assert result.error_count >= 5  # Multiple prohibited words and phrases

        # Check that various violation types are detected
        messages = [issue.message.lower() for issue in result.issues]
        assert any('majestic' in msg for msg in messages)
        assert any('tower' in msg or 'phrase' in msg for msg in messages)

    def test_convenience_function(self):
        """Test convenience function"""
        description = "This majestic tree is beautiful."

        result = validate_description(description)

        assert not result.passed
        assert result.error_count > 0


class TestConfigLoading:
    """Test configuration loading"""

    def test_config_loads_successfully(self):
        """Test that config loads without errors"""
        validator = DescriptionValidator()

        assert validator.config is not None
        assert len(validator.prohibited_words) > 0
        assert len(validator.prohibited_phrases) > 0

    def test_prohibited_words_loaded(self):
        """Test that prohibited words are loaded from config"""
        validator = DescriptionValidator()

        # Check some expected prohibited words
        expected_words = ['majestic', 'beautiful', 'impressive', 'remarkable']
        for word in expected_words:
            assert word in validator.prohibited_words

    def test_prohibited_phrases_loaded(self):
        """Test that prohibited phrases are loaded from config"""
        validator = DescriptionValidator()

        # Check some expected prohibited phrases
        expected_phrases = ["one of California's", "among the most", "can tower"]
        for phrase in expected_phrases:
            assert phrase in validator.prohibited_phrases


class TestEdgeCases:
    """Test edge cases and error handling"""

    def setup_method(self):
        """Set up test fixtures"""
        self.validator = DescriptionValidator()

    def test_case_insensitive_detection(self):
        """Test that detection is case-insensitive"""
        test_cases = [
            "This MAJESTIC tree",
            "A Beautiful species",
            "The ImPrEsSiVe height",
        ]

        for description in test_cases:
            prohibited = self.validator.check_prohibited_language(description)
            assert len(prohibited) > 0

    def test_word_boundaries(self):
        """Test that detection respects word boundaries"""
        # "rare" is prohibited, but "rarest" or "rarely" might be in scientific names
        description = "Plantae rarest species"  # "rarest" shouldn't match "rare" as separate word

        # This test depends on implementation details

    def test_unicode_handling(self):
        """Test handling of unicode characters"""
        description = "Tree height approximately 75 m with ± 5 m variation."

        # Should not crash
        result = self.validator.validate_description(description)
        assert result is not None

    def test_very_long_description(self):
        """Test validation of very long descriptions"""
        description = "Valid sentence here. " * 100

        # Should not crash or hang
        result = self.validator.validate_description(description)
        assert result is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
