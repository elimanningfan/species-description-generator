"""Validator for species descriptions

This module validates generated descriptions against strict accuracy rules,
ensuring no subjective language, proper measurements, and only factual content.
"""

import re
from typing import List, Dict, Any, Set
import logging
import yaml
from pathlib import Path

from . import ValidationResult, ValidationSeverity

logger = logging.getLogger(__name__)


class DescriptionValidator:
    """Validates species descriptions against accuracy rules"""

    def __init__(self, config_path: str = None):
        """
        Initialize validator with configuration

        Args:
            config_path: Path to config.yaml file
        """
        self.config = self._load_config(config_path)
        self.prohibited_words = set(self.config.get('prohibited_words', []))
        self.prohibited_phrases = self.config.get('prohibited_phrases', [])
        self.technical_terms = set(self.config.get('jepson_technical_terms', []))
        self.measurement_patterns = self.config.get('measurement_patterns', {})

        # Compile regex patterns for efficiency
        self._compile_patterns()

    def _load_config(self, config_path: str = None) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if config_path is None:
            # Default to config.yaml in project root
            config_path = Path(__file__).parent.parent / 'config.yaml'

        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {}

    def _compile_patterns(self):
        """Compile regex patterns for efficient matching"""
        # Pattern for measurements
        patterns = self.measurement_patterns
        if patterns:
            with_op = patterns.get('with_operator', '')
            range_pat = patterns.get('range', '')
            exact = patterns.get('exact', '')

            # Combine into single pattern
            combined = f"({with_op}|{range_pat}|{exact})"
            self.measurement_regex = re.compile(combined) if combined else None
        else:
            self.measurement_regex = None

        # Pattern for adjectives (simplified - catches common adjective patterns)
        self.adjective_pattern = re.compile(
            r'\b(very|extremely|quite|highly|remarkably|exceptionally|'
            r'incredibly|unusually|particularly)\s+\w+\b',
            re.IGNORECASE
        )

    def validate_description(self, description: str,
                           source_data: Dict[str, Any] = None) -> ValidationResult:
        """
        Validate a description against all rules

        Args:
            description: The generated description text
            source_data: Dictionary of source data (Jepson, technical terms, etc.)

        Returns:
            ValidationResult with pass/fail and any issues found
        """
        result = ValidationResult(passed=True)

        if not description:
            result.add_issue(ValidationSeverity.ERROR,
                           "Description is empty",
                           suggestion="Generate description text")
            return result

        # Run all validation checks
        self._check_prohibited_language(description, result)
        self._check_prohibited_phrases(description, result)
        self._verify_measurements(description, result)
        self._check_adjectives(description, result, source_data)
        self._check_sentence_count(description, result)

        return result

    def check_prohibited_language(self, text: str) -> List[str]:
        """
        Return list of prohibited words found in text

        Args:
            text: Text to check

        Returns:
            List of prohibited words found
        """
        found = []
        words = re.findall(r'\b\w+\b', text.lower())

        for word in words:
            if word in self.prohibited_words:
                found.append(word)

        return found

    def _check_prohibited_language(self, text: str, result: ValidationResult):
        """Check for prohibited words"""
        prohibited = self.check_prohibited_language(text)

        for word in prohibited:
            result.add_issue(
                ValidationSeverity.ERROR,
                f"Prohibited word found: '{word}'",
                suggestion=f"Remove subjective term '{word}'"
            )

    def _check_prohibited_phrases(self, text: str, result: ValidationResult):
        """Check for prohibited phrases"""
        text_lower = text.lower()

        for phrase in self.prohibited_phrases:
            if phrase.lower() in text_lower:
                result.add_issue(
                    ValidationSeverity.ERROR,
                    f"Prohibited phrase found: '{phrase}'",
                    suggestion=f"Rewrite to avoid phrase '{phrase}'"
                )

    def verify_measurements(self, text: str) -> bool:
        """
        Check all measurements have proper format (units and operators where needed)

        Args:
            text: Text to check

        Returns:
            True if all measurements are properly formatted
        """
        if not self.measurement_regex:
            return True

        # Find all numbers followed by potential unit abbreviations
        number_unit_pattern = re.compile(r'\d+\.?\d*\s*[a-zA-Z]+')
        potential_measurements = number_unit_pattern.findall(text)

        for measurement in potential_measurements:
            # Check if this looks like a measurement (has mm, cm, m, km)
            if re.search(r'\b(mm|cm|m|km)\b', measurement):
                # Verify it matches our proper format
                if not self.measurement_regex.search(measurement):
                    return False

        return True

    def _verify_measurements(self, text: str, result: ValidationResult):
        """Verify all measurements have proper format"""
        if not self.verify_measurements(text):
            result.add_issue(
                ValidationSeverity.ERROR,
                "Measurement found without proper format",
                suggestion="Ensure all measurements include units and operators (less than, greater than, or ranges)"
            )

    def check_adjectives(self, text: str, allowed_terms: List[str] = None) -> List[str]:
        """
        Return adjectives not in allowed technical terms list

        Args:
            text: Text to check
            allowed_terms: List of allowed technical terms from Jepson

        Returns:
            List of unsupported adjectives
        """
        allowed = set(allowed_terms or [])
        allowed.update(self.technical_terms)

        # Find potential problematic adjective patterns
        matches = self.adjective_pattern.finditer(text)
        problematic = []

        for match in matches:
            phrase = match.group(0)
            # Check if this contains any technical terms
            has_technical = any(term in phrase.lower() for term in allowed)
            if not has_technical:
                problematic.append(phrase)

        return problematic

    def _check_adjectives(self, text: str, result: ValidationResult,
                         source_data: Dict[str, Any] = None):
        """Check for unsupported adjectives"""
        allowed_terms = []
        if source_data and 'technical_terms' in source_data:
            allowed_terms = source_data['technical_terms']

        problematic = self.check_adjectives(text, allowed_terms)

        for adj in problematic:
            result.add_issue(
                ValidationSeverity.WARNING,
                f"Potentially unsupported adjective pattern: '{adj}'",
                suggestion="Verify this descriptor comes from Jepson description"
            )

    def _check_sentence_count(self, text: str, result: ValidationResult):
        """Check if sentence count is within acceptable range"""
        output_config = self.config.get('output', {})
        min_sentences = output_config.get('sentences_min', 3)
        max_sentences = output_config.get('sentences_max', 6)

        # Count sentences (simplified - counts periods, exclamations, questions)
        sentence_count = text.count('.') + text.count('!') + text.count('?')

        if sentence_count < min_sentences:
            result.add_issue(
                ValidationSeverity.WARNING,
                f"Description has only {sentence_count} sentences (minimum {min_sentences})",
                suggestion="Add more descriptive content"
            )
        elif sentence_count > max_sentences:
            result.add_issue(
                ValidationSeverity.WARNING,
                f"Description has {sentence_count} sentences (maximum {max_sentences})",
                suggestion="Condense description"
            )

    def validate_against_source(self, description: str,
                               jepson_text: str) -> ValidationResult:
        """
        Validate that description only uses information from Jepson source

        Args:
            description: Generated description
            jepson_text: Original Jepson description

        Returns:
            ValidationResult
        """
        result = ValidationResult(passed=True)

        # Extract technical terms from description
        desc_words = set(re.findall(r'\b\w+\b', description.lower()))

        # Extract technical terms from Jepson
        jepson_words = set(re.findall(r'\b\w+\b', jepson_text.lower()))

        # Check for descriptive words in description that aren't in Jepson
        # (excluding common words, technical terms, and measurement-related words)
        common_words = {
            'a', 'an', 'the', 'is', 'are', 'has', 'have', 'with', 'from', 'to',
            'in', 'at', 'of', 'and', 'or', 'this', 'that', 'these', 'those',
            'species', 'occurs', 'found', 'than', 'less', 'greater', 'approximately'
        }

        measurement_words = {'mm', 'cm', 'm', 'km', 'less', 'greater', 'than', 'approximately'}

        # Words that need verification
        suspect_words = desc_words - jepson_words - common_words - measurement_words - self.technical_terms

        for word in suspect_words:
            # Skip numbers
            if word.isdigit():
                continue

            result.add_issue(
                ValidationSeverity.INFO,
                f"Word not found in Jepson source: '{word}'",
                suggestion="Verify this information comes from source data"
            )

        return result

    def batch_validate(self, descriptions: List[str],
                      source_data_list: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Validate a batch of descriptions and return summary statistics

        Args:
            descriptions: List of description texts
            source_data_list: Optional list of source data dictionaries

        Returns:
            Dictionary with validation statistics
        """
        results = []
        passed_count = 0
        total_errors = 0
        total_warnings = 0

        for i, desc in enumerate(descriptions):
            source_data = source_data_list[i] if source_data_list else None
            result = self.validate_description(desc, source_data)
            results.append(result)

            if result.passed:
                passed_count += 1

            total_errors += result.error_count
            total_warnings += result.warning_count

        return {
            'total': len(descriptions),
            'passed': passed_count,
            'failed': len(descriptions) - passed_count,
            'pass_rate': passed_count / len(descriptions) if descriptions else 0,
            'total_errors': total_errors,
            'total_warnings': total_warnings,
            'results': results,
        }


def validate_description(description: str,
                        source_data: Dict[str, Any] = None,
                        config_path: str = None) -> ValidationResult:
    """
    Convenience function to validate a description

    Args:
        description: Description text to validate
        source_data: Source data dictionary
        config_path: Path to config file

    Returns:
        ValidationResult
    """
    validator = DescriptionValidator(config_path)
    return validator.validate_description(description, source_data)


# Example usage and testing
if __name__ == "__main__":
    # Test case with violations
    test_description = """
    This majestic tree can tower up to 75 meters, with a remarkably steeple-like crown.
    It's one of California's most impressive conifers.
    """

    validator = DescriptionValidator()
    result = validator.validate_description(test_description)

    print(result.get_summary())
    for issue in result.issues:
        print(f"  [{issue.severity.value}] {issue.message}")

    # Expected violations:
    # - "majestic" (prohibited word)
    # - "can tower" (prohibited phrase)
    # - "up to" (prohibited phrase)
    # - "remarkably" (prohibited word)
    # - "one of California's" (prohibited phrase)
    # - "most impressive" (prohibited word)
