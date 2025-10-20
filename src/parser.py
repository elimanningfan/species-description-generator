"""Parser for Jepson eFlora descriptions

This module parses structured Jepson botanical descriptions into usable components,
extracting measurements, characteristics, and structural features.
"""

import re
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class JepsonParser:
    """Parser for Jepson eFlora botanical descriptions"""

    def __init__(self, abbreviations: Optional[Dict[str, str]] = None):
        """
        Initialize parser with abbreviation mappings

        Args:
            abbreviations: Dictionary mapping abbreviations to full text
        """
        self.abbreviations = abbreviations or {
            '<': 'less than',
            '>': 'greater than',
            '+-': 'approximately',
            '±': 'approximately',
            '~': 'approximately',
            '--': ' to ',
            '—': ' to ',
        }

        # Compile regex patterns for efficiency
        self.section_pattern = re.compile(r'([A-Z][a-z\s]+):\s*([^:]+?)(?=\s+[A-Z][a-z]+:|$)')
        self.measurement_pattern = re.compile(r'([<>±~+-]?\s*\d+\.?\d*(?:\s*--\s*\d+\.?\d*)?)\s*(mm|cm|m|km)')
        self.range_pattern = re.compile(r'(\d+\.?\d*)\s*(?:--|—|-)\s*(\d+\.?\d*)')

    def parse(self, description: str) -> Dict[str, Any]:
        """
        Parse a Jepson description into structured components

        Args:
            description: Raw Jepson description text

        Returns:
            Dictionary with parsed sections and characteristics
        """
        if not description or not isinstance(description, str):
            logger.warning("Empty or invalid description provided")
            return {}

        try:
            # Parse into sections (Stem:, Leaf:, Seed Cone:, etc.)
            sections = self._parse_sections(description)

            # Process each section
            parsed = {}
            for section_name, section_text in sections.items():
                parsed[section_name] = self._parse_section(section_text)

            return parsed

        except Exception as e:
            logger.error(f"Error parsing description: {e}")
            return {}

    def _parse_sections(self, description: str) -> Dict[str, str]:
        """
        Split description into labeled sections

        Args:
            description: Raw description text

        Returns:
            Dictionary mapping section names to section text
        """
        sections = {}
        matches = self.section_pattern.finditer(description)

        for match in matches:
            section_name = match.group(1).strip().lower().replace(' ', '_')
            section_text = match.group(2).strip()

            # Handle "Seed Cone", "Pollen Cone" etc - preserve specific names
            # Don't merge "Seed" with "Cone"
            sections[section_name] = section_text

        # If no sections found, treat entire description as 'general'
        if not sections:
            sections['general'] = description.strip()

        return sections

    def _parse_section(self, text: str) -> Dict[str, Any]:
        """
        Parse a single section into structured data

        Args:
            text: Section text

        Returns:
            Dictionary with parsed characteristics
        """
        result = {
            'raw_text': text,
            'measurements': self._extract_measurements(text),
            'characteristics': self._extract_characteristics(text),
        }

        return result

    def _extract_measurements(self, text: str) -> List[Dict[str, str]]:
        """
        Extract measurements with units from text

        Args:
            text: Text to extract from

        Returns:
            List of measurement dictionaries
        """
        measurements = []
        matches = self.measurement_pattern.finditer(text)

        for match in matches:
            value_str = match.group(1).strip()
            unit = match.group(2)

            # Expand abbreviations and convert ranges
            formatted_value = self._format_measurement(value_str)

            measurements.append({
                'raw': f"{value_str} {unit}",
                'formatted': f"{formatted_value} {unit}",
                'value': value_str,
                'unit': unit,
            })

        return measurements

    def _format_measurement(self, value: str) -> str:
        """
        Format a measurement value, expanding abbreviations and ranges

        Args:
            value: Raw measurement value

        Returns:
            Formatted measurement string
        """
        # Check for operators (<, >, etc.)
        for abbrev, expansion in self.abbreviations.items():
            if value.startswith(abbrev):
                value = expansion + ' ' + value[len(abbrev):].strip()

        # Convert ranges (1--2.5 becomes "1 to 2.5")
        range_match = self.range_pattern.search(value)
        if range_match:
            start = range_match.group(1)
            end = range_match.group(2)
            value = self.range_pattern.sub(f"{start} to {end}", value)

        return value.strip()

    def _extract_characteristics(self, text: str) -> List[str]:
        """
        Extract descriptive characteristics from text

        Args:
            text: Text to extract from

        Returns:
            List of characteristic phrases
        """
        # Split on semicolons and commas to get individual characteristics
        # This is a simple approach - could be enhanced with more sophisticated parsing
        characteristics = []

        # Split on semicolons first (major divisions)
        parts = text.split(';')

        for part in parts:
            # Clean up the part
            part = part.strip()
            if part:
                characteristics.append(part)

        return characteristics

    def extract_stem_description(self, parsed_data: Dict[str, Any]) -> str:
        """
        Build a natural language stem description from parsed data

        Args:
            parsed_data: Parsed Jepson data

        Returns:
            Natural language description string
        """
        if 'stem' not in parsed_data:
            return ""

        stem_data = parsed_data['stem']
        parts = []

        # Add characteristics
        if stem_data.get('characteristics'):
            for char in stem_data['characteristics']:
                parts.append(char)

        # If we have measurements, try to integrate them naturally
        if stem_data.get('measurements'):
            # This would need more sophisticated logic based on context
            pass

        return '; '.join(parts) if parts else stem_data.get('raw_text', '')

    def extract_leaf_description(self, parsed_data: Dict[str, Any]) -> str:
        """
        Build a natural language leaf description from parsed data

        Args:
            parsed_data: Parsed Jepson data

        Returns:
            Natural language description string
        """
        if 'leaf' not in parsed_data:
            return ""

        leaf_data = parsed_data['leaf']
        return leaf_data.get('raw_text', '')

    def extract_reproductive_structures(self, parsed_data: Dict[str, Any]) -> str:
        """
        Extract description of cones, flowers, or other reproductive structures

        Args:
            parsed_data: Parsed Jepson data

        Returns:
            Natural language description string
        """
        # Look for seed cone, pollen cone, flower, inflorescence sections
        reproductive_sections = [
            'seed_cone', 'pollen_cone', 'flower', 'inflorescence',
            'fruit', 'seed', 'cone'
        ]

        parts = []
        for section in reproductive_sections:
            if section in parsed_data:
                parts.append(parsed_data[section].get('raw_text', ''))

        return '; '.join(parts) if parts else ""

    def get_technical_terms(self, parsed_data: Dict[str, Any]) -> List[str]:
        """
        Extract all technical botanical terms from parsed data

        These terms are allowed in descriptions because they come from Jepson.

        Args:
            parsed_data: Parsed Jepson data

        Returns:
            List of technical terms found
        """
        terms = []

        # Common botanical terms pattern (simplified - would need comprehensive list)
        botanical_pattern = re.compile(
            r'\b(glabrous|hairy|pubescent|tomentose|scaly|exserted|included|'
            r'linear|lanceolate|ovate|acute|obtuse|steeple-like|pendulous|erect)\b',
            re.IGNORECASE
        )

        for section_data in parsed_data.values():
            if isinstance(section_data, dict) and 'raw_text' in section_data:
                matches = botanical_pattern.finditer(section_data['raw_text'])
                for match in matches:
                    term = match.group(0).lower()
                    if term not in terms:
                        terms.append(term)

        return terms


def parse_jepson_description(description: str,
                             abbreviations: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """
    Convenience function to parse a Jepson description

    Args:
        description: Raw Jepson description text
        abbreviations: Optional custom abbreviation mappings

    Returns:
        Dictionary with parsed sections and characteristics
    """
    parser = JepsonParser(abbreviations)
    return parser.parse(description)


# Example usage and testing
if __name__ == "__main__":
    # Test case from checkpoint requirements
    test_description = "Stem: trunk < 75 m, < 2.6 m wide; mature crown steeple-like"

    parser = JepsonParser()
    result = parser.parse(test_description)

    print("Parsed result:")
    print(result)

    # Expected output structure:
    # {
    #   'stem': {
    #     'raw_text': 'trunk < 75 m, < 2.6 m wide; mature crown steeple-like',
    #     'measurements': [
    #       {'raw': '< 75 m', 'formatted': 'less than 75 m', ...},
    #       {'raw': '< 2.6 m', 'formatted': 'less than 2.6 m', ...}
    #     ],
    #     'characteristics': [
    #       'trunk < 75 m, < 2.6 m wide',
    #       'mature crown steeple-like'
    #     ]
    #   }
    # }
