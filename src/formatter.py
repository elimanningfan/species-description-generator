"""Output formatter for species descriptions

This module formats species descriptions into various output formats,
primarily markdown with headers, metadata, and proper spacing.
"""

import logging
from typing import List, Dict, Any, Optional, TextIO
from pathlib import Path
from datetime import datetime

from . import SpeciesDescription

logger = logging.getLogger(__name__)


class DescriptionFormatter:
    """Formats species descriptions for output"""

    def __init__(self, config_path: str = None):
        """
        Initialize formatter with configuration

        Args:
            config_path: Path to config.yaml file
        """
        self.config = self._load_config(config_path)
        self.output_config = self.config.get('output', {})

    def _load_config(self, config_path: str = None) -> Dict[str, Any]:
        """Load configuration"""
        if config_path is None:
            config_path = Path(__file__).parent.parent / 'config.yaml'

        try:
            import yaml
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {}

    def format_description(self, description: SpeciesDescription) -> str:
        """
        Format single description as markdown

        Args:
            description: SpeciesDescription object

        Returns:
            Formatted markdown string
        """
        parts = []

        # Header with species name
        header = self.create_header(description)
        parts.append(header)

        # Description text
        parts.append(description.description_text)

        # Metadata (if enabled)
        if self.output_config.get('include_metadata', True):
            metadata = self.create_metadata(description)
            if metadata:
                parts.append(metadata)

        # Separator
        parts.append("---")

        return '\n\n'.join(parts)

    def create_header(self, description: SpeciesDescription) -> str:
        """
        Generate markdown header with badges

        Args:
            description: SpeciesDescription object

        Returns:
            Formatted header string
        """
        record = description.record

        # Build scientific name with variety if present
        scientific_name = f"{record.genus} {record.species}"
        if record.variety:
            scientific_name += f" var. {record.variety}"

        # Common name
        common_name = record.common_name_1 or "No common name"

        # Title line
        title = f"### {scientific_name} ({common_name})"

        # Metadata badges
        badges = []

        # Family
        if record.family:
            badges.append(f"**Family:** {record.family}")

        # Status (conservation status)
        status_parts = []
        if record.california_rare_plant_rank:
            status_parts.append(f"CRPR {record.california_rare_plant_rank}")
        if record.federal_listing_status:
            status_parts.append(f"Federal: {record.federal_listing_status}")
        if record.state_listing_status:
            status_parts.append(f"State: {record.state_listing_status}")

        if status_parts:
            badges.append(f"**Status:** {', '.join(status_parts)}")
        else:
            badges.append(f"**Status:** Not listed")

        # Plant type
        if record.plant_type:
            badges.append(f"**Type:** {record.plant_type}")

        # Native status
        if record.native:
            badges.append(f"**Native:** {record.native}")

        badge_line = " | ".join(badges)

        return f"{title}\n{badge_line}"

    def create_metadata(self, description: SpeciesDescription) -> str:
        """
        Create metadata section

        Args:
            description: SpeciesDescription object

        Returns:
            Formatted metadata string
        """
        parts = []

        record = description.record

        # Synonyms
        if record.synonyms:
            synonyms_text = ', '.join(record.synonyms)
            parts.append(f"**Synonyms:** {synonyms_text}")

        # Flowering time
        if record.flowering_time:
            parts.append(f"**Flowering:** {record.flowering_time}")

        # Wetland status
        if record.usace_wetland_status:
            parts.append(f"**Wetland Status:** {record.usace_wetland_status}")

        # Validation status (for QC)
        validation_emoji = "✓" if description.validation_passed else "✗"
        parts.append(f"**Validation:** {validation_emoji}")

        if parts:
            return '\n'.join(parts)

        return ""

    def compile_batch(self, descriptions: List[SpeciesDescription],
                     output_path: str, mode: str = 'w') -> None:
        """
        Write batch of descriptions to output file

        Args:
            descriptions: List of SpeciesDescription objects
            output_path: Path to output file
            mode: File open mode ('w' for write, 'a' for append)
        """
        try:
            with open(output_path, mode, encoding='utf-8') as f:
                # Write header if new file
                if mode == 'w':
                    self._write_file_header(f)

                # Write descriptions
                for description in descriptions:
                    formatted = self.format_description(description)
                    f.write(formatted + '\n\n')

            logger.info(f"Wrote {len(descriptions)} descriptions to {output_path}")

        except Exception as e:
            logger.error(f"Error writing to {output_path}: {e}")
            raise

    def _write_file_header(self, file: TextIO) -> None:
        """Write header to output file"""
        header = f"""# Species Descriptions

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

"""
        file.write(header)

    def compile_by_family(self, descriptions: List[SpeciesDescription],
                         output_dir: str) -> None:
        """
        Write descriptions to separate files by family

        Args:
            descriptions: List of SpeciesDescription objects
            output_dir: Directory to write files to
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Group by family
        by_family: Dict[str, List[SpeciesDescription]] = {}
        for desc in descriptions:
            family = desc.record.family or "Unknown"
            if family not in by_family:
                by_family[family] = []
            by_family[family].append(desc)

        # Write each family to separate file
        for family, family_descriptions in by_family.items():
            # Sanitize family name for filename
            safe_family = family.replace(' ', '_').replace('/', '_')
            file_path = output_path / f"{safe_family}.md"

            self.compile_batch(family_descriptions, str(file_path), mode='w')
            logger.info(f"Wrote {len(family_descriptions)} descriptions for {family}")

    def compile_by_genus(self, descriptions: List[SpeciesDescription],
                        output_dir: str) -> None:
        """
        Write descriptions to separate files by genus

        Args:
            descriptions: List of SpeciesDescription objects
            output_dir: Directory to write files to
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Group by genus
        by_genus: Dict[str, List[SpeciesDescription]] = {}
        for desc in descriptions:
            genus = desc.record.genus or "Unknown"
            if genus not in by_genus:
                by_genus[genus] = []
            by_genus[genus].append(desc)

        # Write each genus to separate file
        for genus, genus_descriptions in by_genus.items():
            file_path = output_path / f"{genus}.md"

            self.compile_batch(genus_descriptions, str(file_path), mode='w')
            logger.info(f"Wrote {len(genus_descriptions)} descriptions for {genus}")

    def generate_summary_statistics(self, descriptions: List[SpeciesDescription]) -> str:
        """
        Generate summary statistics for batch

        Args:
            descriptions: List of SpeciesDescription objects

        Returns:
            Formatted statistics string
        """
        total = len(descriptions)
        passed = sum(1 for d in descriptions if d.validation_passed)
        failed = total - passed

        # Count by family
        families = set(d.record.family for d in descriptions if d.record.family)

        # Count by type
        types = {}
        for d in descriptions:
            ptype = d.record.plant_type or "Unknown"
            types[ptype] = types.get(ptype, 0) + 1

        # Sentence and word statistics
        sentence_counts = [d.sentence_count for d in descriptions]
        word_counts = [d.word_count for d in descriptions]

        avg_sentences = sum(sentence_counts) / total if total > 0 else 0
        avg_words = sum(word_counts) / total if total > 0 else 0

        # Build report
        report = f"""# Generation Summary

**Total Descriptions:** {total}
**Validation:** {passed} passed, {failed} failed ({passed/total*100:.1f}% pass rate)

**Taxonomic Coverage:**
- Families: {len(families)}
- Genera: {len(set(d.record.genus for d in descriptions))}

**Plant Types:**
"""
        for ptype, count in sorted(types.items(), key=lambda x: x[1], reverse=True):
            report += f"- {ptype}: {count}\n"

        report += f"""
**Description Statistics:**
- Average sentences per description: {avg_sentences:.1f}
- Average words per description: {avg_words:.1f}
- Shortest description: {min(word_counts)} words
- Longest description: {max(word_counts)} words

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        return report

    def write_summary(self, descriptions: List[SpeciesDescription],
                     output_path: str) -> None:
        """
        Write summary statistics to file

        Args:
            descriptions: List of SpeciesDescription objects
            output_path: Path to summary file
        """
        summary = self.generate_summary_statistics(descriptions)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(summary)

        logger.info(f"Wrote summary to {output_path}")


def format_description(description: SpeciesDescription, config_path: str = None) -> str:
    """
    Convenience function to format a single description

    Args:
        description: SpeciesDescription object
        config_path: Optional path to config file

    Returns:
        Formatted markdown string
    """
    formatter = DescriptionFormatter(config_path)
    return formatter.format_description(description)


# Example usage
if __name__ == "__main__":
    from src import SpeciesRecord

    # Create test description
    test_record = SpeciesRecord(
        full_name="Pinus jeffreyi",
        genus="Pinus",
        species="jeffreyi",
        variety=None,
        common_name_1="Jeffrey pine",
        family="Pinaceae",
        plant_type="tree",
        native="native",
        california_rare_plant_rank=None,
        counties=["Siskiyou", "Shasta"],
        elevation_range="1000-2500 m",
    )

    test_description = SpeciesDescription(
        record=test_record,
        description_text="Pinus jeffreyi has a trunk less than 75 m tall. This species occurs in Siskiyou County and Shasta County at elevations from 1000 to 2500 m. The leaves are in bundles of 3, blue-green, 12 to 23 cm long.",
        validation_passed=True,
    )

    formatter = DescriptionFormatter()
    formatted = formatter.format_description(test_description)

    print(formatted)
