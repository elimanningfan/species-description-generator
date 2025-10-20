"""Educational description generator

This module generates plain-language, field-guide style descriptions
suitable for general audiences and educational purposes.

Based on the plant-description-writer skill approach.
"""

import re
import logging
from typing import Dict, Any, Optional, List

from . import SpeciesRecord, SpeciesDescription
from .parser import JepsonParser

logger = logging.getLogger(__name__)


class TechnicalTranslator:
    """Translates technical botanical terms to plain language"""

    # Translation dictionary based on plant-description-writer guidelines
    TRANSLATIONS = {
        # Surface characteristics
        'glabrous': 'smooth',
        'pubescent': 'hairy',
        'tomentose': 'woolly',
        'villose': 'hairy',
        'hirsute': 'hairy',
        'scabrous': 'rough',
        'glandular': 'with glands',

        # Position/arrangement
        'adaxially': 'on the upper surface',
        'abaxially': 'on the lower surface',
        'exserted': 'extending beyond',
        'included': 'contained within',
        '2-ranked': 'arranged in two rows',
        'alternate': 'arranged alternately',
        'opposite': 'arranged oppositely',

        # Shape/form
        'steeple-like': 'pointed, cone-shaped',
        'linear': 'narrow and elongated',
        'lanceolate': 'lance-shaped',
        'ovate': 'egg-shaped',
        'cordate': 'heart-shaped',
        'deltoid': 'triangular',

        # Other terms
        'bract': 'modified leaf',
        'resinous': 'sticky with resin',
        'sessile': 'without a stalk',
        'pendulous': 'hanging downward',
        'erect': 'upright',
    }

    def __init__(self):
        """Initialize translator with patterns"""
        # Compile regex patterns for common technical phrases
        self.patterns = [
            (re.compile(r'\+-\s*(\w+)'), r'somewhat \1'),  # +- scaly -> somewhat scaly
            (re.compile(r'< (\d+\.?\d*)\s*(m|cm|mm)'), self._format_less_than),  # < 75 m
            (re.compile(r'> (\d+\.?\d*)\s*(m|cm|mm)'), self._format_greater_than),  # > 10 m
            (re.compile(r'(\d+\.?\d*)--(\d+\.?\d*)\s*(m|cm|mm)'), r'\1 to \2 \3'),  # 3--9 cm
        ]

    def _format_less_than(self, match):
        """Format 'less than' measurements in plain language"""
        value = match.group(1)
        unit = match.group(2)

        # Convert to full unit names
        unit_names = {'m': 'meters', 'cm': 'centimeters', 'mm': 'millimeters'}
        unit_full = unit_names.get(unit, unit)

        return f"up to {value} {unit_full}"

    def _format_greater_than(self, match):
        """Format 'greater than' measurements"""
        value = match.group(1)
        unit = match.group(2)
        unit_names = {'m': 'meters', 'cm': 'centimeters', 'mm': 'millimeters'}
        unit_full = unit_names.get(unit, unit)

        return f"over {value} {unit_full}"

    def translate(self, text: str) -> str:
        """
        Translate technical botanical text to plain language

        Args:
            text: Technical text to translate

        Returns:
            Plain language version
        """
        if not text:
            return text

        result = text

        # Apply regex patterns first
        for pattern, replacement in self.patterns:
            if callable(replacement):
                result = pattern.sub(replacement, result)
            else:
                result = pattern.sub(replacement, result)

        # Apply word translations
        for technical, plain in self.TRANSLATIONS.items():
            # Use word boundaries to avoid partial matches
            pattern = re.compile(r'\b' + re.escape(technical) + r'\b', re.IGNORECASE)
            result = pattern.sub(plain, result)

        return result


class EducationalGenerator:
    """Generates educational, plain-language descriptions"""

    # Proper nouns that should remain capitalized in common names
    PROPER_NOUNS = {
        # Geographic regions
        'pacific', 'atlantic', 'california', 'mojave', 'sonoran', 'colorado',
        'sierra', 'cascade', 'rocky', 'great', 'basin', 'channel', 'islands',
        'north', 'northern', 'south', 'southern', 'east', 'eastern', 'west', 'western',

        # California places
        'san', 'santa', 'diego', 'francisco', 'bernardino', 'luis', 'obispo',
        'barbara', 'monica', 'benito', 'mateo', 'cruz', 'clemente', 'catalina',
        'monterey', 'marin', 'alameda', 'contra', 'costa', 'valley', 'coast',
        'humboldt', 'mendocino', 'shasta', 'siskiyou', 'tehama', 'butte',
        'nevada', 'placer', 'eldorado', 'alpine', 'tuolumne', 'mariposa',
        'fresno', 'kings', 'tulare', 'kern', 'ventura', 'riverside', 'imperial',

        # Other geographic
        'mexico', 'mexican', 'arizona', 'oregon', 'nevada', 'utah', 'texas',
        'british', 'columbia', 'washington', 'baja', 'desert', 'valley',

        # Native peoples and historical figures
        'panamint', 'mono', 'yosemite', 'tahoe',
    }

    # People's names (possessive forms)
    PEOPLE_PATTERNS = [
        r"(\w+)'s",  # Matches: Palmer's, Darwin's, Fremont's, etc.
    ]

    def __init__(self):
        """Initialize educational generator"""
        self.parser = JepsonParser()
        self.translator = TechnicalTranslator()

    def _format_common_name(self, common_name: str) -> str:
        """
        Format common name with proper capitalization rules

        Only capitalize proper nouns (places, people, geographic features).
        Keep descriptive words lowercase.

        Args:
            common_name: Raw common name from database

        Returns:
            Properly formatted common name

        Examples:
            "Pacific Silver Fir" -> "Pacific silver fir"
            "Palmer's Abutilon" -> "Palmer's abutilon"
            "Common Yarrow" -> "common yarrow"
        """
        if not common_name:
            return common_name

        # Split into words
        words = common_name.split()
        formatted_words = []

        for i, word in enumerate(words):
            word_lower = word.lower()

            # Check for possessive (e.g., "Palmer's", "Darwin's")
            if "'" in word:
                # Capitalize the name part before the apostrophe
                parts = word.split("'")
                formatted_words.append(parts[0].capitalize() + "'" + parts[1].lower())
                continue

            # Check if word is in proper nouns list
            if word_lower in self.PROPER_NOUNS:
                formatted_words.append(word.capitalize())
            else:
                # Keep lowercase for descriptive words
                formatted_words.append(word_lower)

        return ' '.join(formatted_words)

    def generate_description(self, record: SpeciesRecord) -> SpeciesDescription:
        """
        Generate educational description in field-guide style

        Args:
            record: SpeciesRecord with source data

        Returns:
            SpeciesDescription with educational text (3-5 sentences)
        """
        try:
            # Parse Jepson description
            parsed_jepson = {}
            if record.jepson_description:
                parsed_jepson = self.parser.parse(record.jepson_description)

            # Build educational description
            sentences = []

            # Sentence 1: Introduction with identification
            intro = self._build_introduction(record, parsed_jepson)
            if intro:
                sentences.append(intro)

            # Sentence 2: Physical description
            physical = self._build_physical_description(record, parsed_jepson)
            if physical:
                sentences.append(physical)

            # Sentence 3: Habitat and location
            habitat = self._build_habitat_description(record)
            if habitat:
                sentences.append(habitat)

            # Sentence 4 (optional): Distinguishing features
            if len(sentences) < 5:  # Only add if we have room
                distinguishing = self._build_distinguishing_features(record, parsed_jepson)
                if distinguishing:
                    sentences.append(distinguishing)

            # Sentence 5 (optional): Conservation or ecological note
            if len(sentences) < 5:
                additional = self._build_additional_context(record)
                if additional:
                    sentences.append(additional)

            # Combine sentences (target 3-5)
            description_text = ' '.join(sentences[:5])  # Max 5 sentences

            # Ensure we have at least 3 sentences
            if len(sentences) < 3:
                # Add a fallback sentence if too short
                fallback = self._build_fallback_sentence(record)
                if fallback:
                    sentences.append(fallback)
                    description_text = ' '.join(sentences)

            return SpeciesDescription(
                record=record,
                description_text=description_text,
                parsed_jepson=parsed_jepson,
                validation_passed=True,  # Educational mode has different validation
            )

        except Exception as e:
            logger.error(f"Error generating educational description for {record.full_name}: {e}")
            # Return minimal description
            return SpeciesDescription(
                record=record,
                description_text=self._build_minimal_description(record),
                validation_passed=False,
            )

    def _build_introduction(self, record: SpeciesRecord, parsed_jepson: Dict[str, Any]) -> str:
        """
        Build opening sentence with identification

        Format: "The [Common Name] is a [size] [type] [native status] to [location]..."
        """
        parts = []

        # Start with "The [Common Name]"
        if record.common_name_1:
            formatted_name = self._format_common_name(record.common_name_1)
            parts.append(f"The {formatted_name} is")
        else:
            parts.append(f"{record.genus} {record.species} is")

        # Add article (a/an)
        article = "an" if record.plant_type and record.plant_type[0].lower() in 'aeiou' else "a"

        # Add size descriptor if we can extract it
        size_desc = self._get_size_descriptor(parsed_jepson)
        if size_desc:
            parts.append(f"{article} {size_desc}")
        elif record.plant_type:
            parts.append(f"{article} {record.plant_type}")

        # Add native status
        if record.native and 'native' in record.native.lower():
            parts.append("native to California")

        # Add primary habitat or type info
        if not parts[-1].endswith("California"):
            if record.habitat:
                # Take first habitat type
                first_habitat = record.habitat.split(';')[0].strip()
                parts.append(f"found in {first_habitat}")

        return ' '.join(parts) + '.'

    def _get_size_descriptor(self, parsed_jepson: Dict[str, Any]) -> Optional[str]:
        """Extract size descriptor from parsed Jepson data"""
        if 'stem' not in parsed_jepson:
            return None

        stem_text = parsed_jepson['stem'].get('raw_text', '')

        # Look for height measurements
        height_match = re.search(r'< (\d+)\s*m', stem_text)
        if height_match:
            height = int(height_match.group(1))
            if height >= 50:
                return "tall tree"
            elif height >= 20:
                return "tree"
            elif height >= 5:
                return "small tree or large shrub"
            else:
                return "shrub"

        return None

    def _build_physical_description(self, record: SpeciesRecord, parsed_jepson: Dict[str, Any]) -> str:
        """
        Build sentence describing physical appearance

        Focus on observable features: bark, crown, leaves, etc.
        """
        features = []

        # Extract key visual features from Jepson
        if 'stem' in parsed_jepson:
            stem_features = self._extract_visual_features(parsed_jepson['stem'])
            if stem_features:
                features.extend(stem_features)

        if 'leaf' in parsed_jepson or 'leaves' in parsed_jepson:
            leaf_data = parsed_jepson.get('leaf') or parsed_jepson.get('leaves')
            leaf_features = self._extract_visual_features(leaf_data)
            if leaf_features:
                features.extend(leaf_features)

        if not features:
            return ""

        # Translate technical terms
        translated_features = [self.translator.translate(f) for f in features[:3]]  # Max 3 features

        # Combine into sentence
        if len(translated_features) == 1:
            return f"It has {translated_features[0]}."
        elif len(translated_features) == 2:
            return f"It has {translated_features[0]} and {translated_features[1]}."
        else:
            return f"It features {', '.join(translated_features[:-1])}, and {translated_features[-1]}."

    def _extract_visual_features(self, section_data: Dict[str, Any]) -> List[str]:
        """Extract observable visual features from a section"""
        if not section_data:
            return []

        raw_text = section_data.get('raw_text', '')
        features = []

        # Split on semicolons to get features
        parts = raw_text.split(';')
        for part in parts[:3]:  # Take first 3 features
            part = part.strip()
            if part and len(part) > 5:  # Skip very short fragments
                features.append(part)

        return features

    def _build_habitat_description(self, record: SpeciesRecord) -> str:
        """Build sentence about habitat and location"""
        parts = []

        # Elevation
        if record.elevation_range:
            elev_formatted = self._format_elevation(record.elevation_range)
            if elev_formatted:
                parts.append(f"at elevations of {elev_formatted}")

        # Habitat
        if record.habitat:
            habitats = [h.strip() for h in record.habitat.split(';')]
            if len(habitats) == 1:
                habitat_text = habitats[0]
            else:
                habitat_text = f"{habitats[0]} and {habitats[1]}"
            parts.append(f"in {habitat_text}")

        # Counties (if limited distribution)
        if record.counties and len(record.counties) <= 3:
            county_text = ', '.join(record.counties)
            parts.append(f"found in {county_text}")

        if not parts:
            return ""

        # Start with appropriate verb
        if "at elevations" in ' '.join(parts):
            return f"This species thrives {' '.join(parts)}."
        else:
            return f"It is {' '.join(parts)}."

    def _format_elevation(self, elevation_range: str) -> str:
        """Format elevation for educational style"""
        # Convert "1700-2140 m" to "1,700 to 2,140 meters"
        match = re.match(r'(\d+)-(\d+)\s*m', elevation_range)
        if match:
            low = int(match.group(1))
            high = int(match.group(2))
            return f"{low:,} to {high:,} meters"

        # Handle "< 700 m" format
        match = re.match(r'<\s*(\d+)\s*m', elevation_range)
        if match:
            value = int(match.group(1))
            return f"below {value:,} meters"

        return elevation_range

    def _build_distinguishing_features(self, record: SpeciesRecord, parsed_jepson: Dict[str, Any]) -> str:
        """Build sentence highlighting unique or distinguishing characteristics"""

        # Look for distinctive reproductive structures
        if 'seed_cone' in parsed_jepson or 'cone' in parsed_jepson:
            cone_data = parsed_jepson.get('seed_cone') or parsed_jepson.get('cone')
            cone_text = cone_data.get('raw_text', '')
            if cone_text:
                translated = self.translator.translate(cone_text)
                return f"Its cones are distinctive, with {translated}."

        if 'flower' in parsed_jepson:
            flower_text = parsed_jepson['flower'].get('raw_text', '')
            if flower_text:
                translated = self.translator.translate(flower_text)
                return f"The flowers are notable, featuring {translated}."

        return ""

    def _build_additional_context(self, record: SpeciesRecord) -> str:
        """Build sentence with conservation status or ecological note"""

        # Check for state or federal listing (these are "rare" designations)
        has_state_federal = False
        status_parts = []

        if record.federal_listing_status and record.federal_listing_status.lower() not in ['none', 'not listed', '']:
            status_parts.append(f"federally listed as {record.federal_listing_status}")
            has_state_federal = True

        if record.state_listing_status and record.state_listing_status.lower() not in ['none', 'not listed', '']:
            status_parts.append(f"state listed as {record.state_listing_status}")
            has_state_federal = True

        # If state or federal listing exists, describe as "rare"
        if has_state_federal:
            if len(status_parts) == 1:
                return f"This rare plant is {status_parts[0]}."
            else:
                return f"This rare plant is {status_parts[0]} and {status_parts[1]}."

        # California Rare Plant Rank (CRPR) - just state the fact, don't call it "rare"
        if record.california_rare_plant_rank:
            rank = record.california_rare_plant_rank
            return f"This species has a California Rare Plant Rank of {rank}."

        # Jepson notes (if brief and relevant)
        if record.jepson_eflora_other_notes:
            notes = record.jepson_eflora_other_notes.strip()
            if len(notes) < 100:  # Only use if brief
                return notes if notes.endswith('.') else notes + '.'

        return ""

    def _build_fallback_sentence(self, record: SpeciesRecord) -> str:
        """Build a fallback sentence when we need more content"""
        if record.family:
            return f"It belongs to the {record.family} family."
        return ""

    def _build_minimal_description(self, record: SpeciesRecord) -> str:
        """Build minimal description when generation fails"""
        if record.common_name_1:
            name = self._format_common_name(record.common_name_1)
        else:
            name = f"{record.genus} {record.species}"
        plant_type = record.plant_type or "plant"

        parts = [f"The {name} is a {plant_type}"]

        if record.native and 'native' in record.native.lower():
            parts.append("native to California")

        if record.family:
            parts.append(f"in the {record.family} family")

        return ' '.join(parts) + '.'

    def generate_batch(self, records: List[SpeciesRecord]) -> List[SpeciesDescription]:
        """
        Generate educational descriptions for a batch of records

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
                logger.error(f"Error in batch processing {record.full_name}: {e}")
                # Create minimal description
                minimal = SpeciesDescription(
                    record=record,
                    description_text=self._build_minimal_description(record),
                    validation_passed=False,
                )
                descriptions.append(minimal)

        return descriptions


def generate_educational_description(record: SpeciesRecord) -> SpeciesDescription:
    """
    Convenience function to generate a single educational description

    Args:
        record: SpeciesRecord with source data

    Returns:
        SpeciesDescription with educational text
    """
    generator = EducationalGenerator()
    return generator.generate_description(record)
