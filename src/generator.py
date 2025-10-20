"""Description generator

This module generates species descriptions from templates using source data,
ensuring accuracy and consistency across all descriptions.
"""

import logging
from typing import Dict, Any, Optional, List
from pathlib import Path

from . import SpeciesRecord, SpeciesDescription
from .parser import JepsonParser
from .validator import DescriptionValidator

logger = logging.getLogger(__name__)


class DescriptionGenerator:
    """Generates species descriptions from templates and source data"""

    def __init__(self, config_path: str = None):
        """
        Initialize generator with parser and validator

        Args:
            config_path: Path to config.yaml file
        """
        self.parser = JepsonParser()
        self.validator = DescriptionValidator(config_path)

        # Load configuration
        self.config = self.validator.config

    def generate_description(self, record: SpeciesRecord) -> SpeciesDescription:
        """
        Generate complete description from record

        Args:
            record: SpeciesRecord with source data

        Returns:
            SpeciesDescription with generated text and metadata
        """
        try:
            # Parse Jepson description if available
            parsed_jepson = {}
            if record.jepson_description:
                parsed_jepson = self.parser.parse(record.jepson_description)

            # Build description sentences
            sentences = []

            # Sentence 1-2: Physical description
            physical = self.build_physical_sentence(record, parsed_jepson)
            if physical:
                sentences.append(physical)

            # Sentence 3: Distribution
            distribution = self.build_distribution_sentence(record)
            if distribution:
                sentences.append(distribution)

            # Sentence 4: Features (leaves/characteristics)
            features = self.build_features_sentence(record, parsed_jepson)
            if features:
                sentences.append(features)

            # Sentence 5: Reproductive structures (optional)
            reproductive = self.build_reproductive_sentence(record, parsed_jepson)
            if reproductive:
                sentences.append(reproductive)

            # Sentence 6: External range (optional)
            external_range = self.build_range_sentence(record)
            if external_range:
                sentences.append(external_range)

            # Additional notes (optional)
            notes = self.build_notes_sentence(record)
            if notes:
                sentences.append(notes)

            # Combine sentences
            description_text = ' '.join(sentences)

            # Create description object
            description = SpeciesDescription(
                record=record,
                description_text=description_text,
                parsed_jepson=parsed_jepson,
            )

            # Validate description
            technical_terms = self.parser.get_technical_terms(parsed_jepson)
            validation_result = self.validator.validate_description(
                description_text,
                source_data={'technical_terms': technical_terms}
            )

            description.validation_passed = validation_result.passed

            if not validation_result.passed:
                logger.warning(
                    f"Generated description for {record.full_name} failed validation: "
                    f"{validation_result.get_summary()}"
                )

            return description

        except Exception as e:
            logger.error(f"Error generating description for {record.full_name}: {e}")
            # Return minimal description
            return SpeciesDescription(
                record=record,
                description_text=f"{record.genus} {record.species} is a {record.plant_type or 'plant'} "
                                f"in the {record.family or 'unknown'} family.",
                validation_passed=False,
            )

    def build_physical_sentence(self, record: SpeciesRecord,
                                parsed_jepson: Dict[str, Any]) -> str:
        """
        Build sentence 1-2 from Jepson stem data

        Args:
            record: Species record
            parsed_jepson: Parsed Jepson data

        Returns:
            Physical description sentence
        """
        parts = []

        # Start with scientific name
        name_part = f"{record.genus} {record.species}"
        if record.variety:
            name_part += f" {record.variety}"

        # Try to extract stem/trunk information
        if 'stem' in parsed_jepson:
            stem_data = parsed_jepson['stem']
            stem_text = stem_data.get('raw_text', '')

            if stem_text:
                # Format: "Genus species has {stem description}"
                return f"{name_part} has {stem_text}."

        # If no stem data, try general description
        if 'general' in parsed_jepson:
            general_text = parsed_jepson['general'].get('raw_text', '')
            if general_text:
                # Take first sentence or first 100 chars
                first_sentence = general_text.split('.')[0].strip()
                if first_sentence:
                    return f"{name_part} has {first_sentence}."

        # Fallback: basic taxonomic description
        if record.plant_type and record.family:
            return f"{name_part} is a {record.plant_type} in the {record.family} family."
        elif record.plant_type:
            return f"{name_part} is a {record.plant_type}."
        elif record.family:
            return f"{name_part} is in the {record.family} family."

        # Absolute fallback for minimal data
        return f"{name_part} is a plant species."

    def build_distribution_sentence(self, record: SpeciesRecord) -> str:
        """
        Build sentence 3 from location/habitat data

        Args:
            record: Species record

        Returns:
            Distribution sentence
        """
        parts = []

        # Counties
        if record.counties and len(record.counties) > 0:
            # Filter out empty strings
            counties = [c for c in record.counties if c and c.strip()]
            if counties:
                if len(counties) == 1:
                    county_text = f"{counties[0]}"
                elif len(counties) == 2:
                    county_text = f"{counties[0]} and {counties[1]}"
                elif len(counties) <= 5:
                    county_text = ', '.join(counties[:-1]) + f", and {counties[-1]}"
                else:
                    # For many counties, summarize
                    county_text = f"{len(counties)} California counties including {counties[0]}, {counties[1]}, and {counties[2]}"

                parts.append(f"in {county_text}")

        # Elevation
        if record.elevation_range:
            elev_text = self._format_elevation(record.elevation_range)
            if elev_text:
                parts.append(f"at elevations {elev_text}")

        # Habitat
        if record.habitat:
            parts.append(f"in {record.habitat}")

        if parts:
            location_text = ' '.join(parts)
            return f"This species occurs {location_text}."

        return ""

    def build_features_sentence(self, record: SpeciesRecord,
                               parsed_jepson: Dict[str, Any]) -> str:
        """
        Build sentence 4 from Jepson leaf data

        Args:
            record: Species record
            parsed_jepson: Parsed Jepson data

        Returns:
            Features sentence
        """
        # Try leaf description first
        if 'leaf' in parsed_jepson:
            leaf_text = parsed_jepson['leaf'].get('raw_text', '')
            if leaf_text:
                return f"The leaves are {leaf_text}."

        # Try other characteristic sections
        for section in ['leaves', 'foliage', 'blade', 'petiole']:
            if section in parsed_jepson:
                text = parsed_jepson[section].get('raw_text', '')
                if text:
                    return f"The {section} are {text}."

        return ""

    def build_reproductive_sentence(self, record: SpeciesRecord,
                                   parsed_jepson: Dict[str, Any]) -> str:
        """
        Build sentence 5 from Jepson reproductive structure data

        Args:
            record: Species record
            parsed_jepson: Parsed Jepson data

        Returns:
            Reproductive structures sentence
        """
        # Look for reproductive structure sections
        reproductive_sections = {
            'seed_cone': 'seed cones',
            'pollen_cone': 'pollen cones',
            'cone': 'cones',
            'flower': 'flowers',
            'inflorescence': 'inflorescence',
            'fruit': 'fruit',
            'seed': 'seeds',
        }

        for section_key, display_name in reproductive_sections.items():
            if section_key in parsed_jepson:
                text = parsed_jepson[section_key].get('raw_text', '')
                if text:
                    return f"The {display_name} are {text}."

        return ""

    def build_range_sentence(self, record: SpeciesRecord) -> str:
        """
        Build sentence 6 from external distribution data (if available)

        Args:
            record: Species record

        Returns:
            Range sentence with citation
        """
        if record.distribution_outside_of_california:
            dist = record.distribution_outside_of_california.strip()
            if dist and dist.lower() not in ['none', 'n/a', 'na', '']:
                # Always cite source for external information
                return f"According to distribution data, the species' range extends {dist}."

        return ""

    def build_notes_sentence(self, record: SpeciesRecord) -> str:
        """
        Build notes sentence from Jepson eFlora other notes (if available)

        Args:
            record: Species record

        Returns:
            Notes sentence with citation
        """
        if record.jepson_eflora_other_notes:
            notes = record.jepson_eflora_other_notes.strip()
            if notes and notes.lower() not in ['none', 'n/a', 'na', '']:
                # Always cite Jepson eFlora
                return f"According to Jepson eFlora, {notes}."

        return ""

    def _format_elevation(self, elevation_range: str) -> str:
        """
        Format elevation range text

        Args:
            elevation_range: Raw elevation text

        Returns:
            Formatted elevation text
        """
        if not elevation_range:
            return ""

        # Try to parse common formats
        # "1000-2500 m" or "1000 to 2500 m" or "< 1000 m" etc.

        import re

        # Replace various separators with "to"
        formatted = elevation_range
        formatted = re.sub(r'[-–—]', ' to ', formatted)

        # Ensure "m" or "meters" is present
        if not re.search(r'\b(m|meters?)\b', formatted, re.IGNORECASE):
            formatted += ' m'

        # Handle operators
        formatted = formatted.replace('<', 'less than')
        formatted = formatted.replace('>', 'greater than')

        return formatted.strip()

    def generate_batch(self, records: List[SpeciesRecord]) -> List[SpeciesDescription]:
        """
        Generate descriptions for a batch of records

        Args:
            records: List of SpeciesRecord objects

        Returns:
            List of SpeciesDescription objects
        """
        descriptions = []

        for record in records:
            try:
                description = self.generate_description(record)
                descriptions.append(description)
            except Exception as e:
                logger.error(f"Error generating description for {record.full_name}: {e}")
                # Create minimal description
                minimal = SpeciesDescription(
                    record=record,
                    description_text=f"{record.genus} {record.species} ({record.family}).",
                    validation_passed=False,
                )
                descriptions.append(minimal)

        return descriptions


def generate_description(record: SpeciesRecord, config_path: str = None) -> SpeciesDescription:
    """
    Convenience function to generate a single description

    Args:
        record: SpeciesRecord with source data
        config_path: Optional path to config file

    Returns:
        SpeciesDescription
    """
    generator = DescriptionGenerator(config_path)
    return generator.generate_description(record)


# Example usage
if __name__ == "__main__":
    # Test with a sample record
    test_record = SpeciesRecord(
        full_name="Pinus jeffreyi",
        genus="Pinus",
        species="jeffreyi",
        common_name_1="Jeffrey pine",
        family="Pinaceae",
        plant_type="tree",
        native="native",
        counties=["Siskiyou", "Shasta", "Plumas"],
        elevation_range="1000-2500 m",
        habitat="yellow pine forest, red fir forest",
        jepson_description="Stem: trunk < 75 m, < 2.6 m wide; mature crown steeple-like; bark red-brown. "
                          "Leaf: in bundles of 3, blue-green, 12--23 cm, persisting 5--8 years. "
                          "Seed Cone: 12--25 cm, yellow-brown, nearly sessile.",
    )

    generator = DescriptionGenerator()
    description = generator.generate_description(test_record)

    print(f"Generated description for {test_record.full_name}:")
    print(description.description_text)
    print(f"\nValidation: {'PASSED' if description.validation_passed else 'FAILED'}")
    print(f"Sentences: {description.sentence_count}, Words: {description.word_count}")
