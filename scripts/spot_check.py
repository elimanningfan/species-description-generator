#!/usr/bin/env python3
"""
Generate random sample of descriptions for human review

This script selects random descriptions and presents them side-by-side
with their source data for quality control review.
"""

import sys
import random
import argparse
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
import re

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import SpeciesDatabase


class MarkdownParser:
    """Parse species descriptions from markdown output"""

    def __init__(self):
        pass

    def parse_file(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Parse markdown file and extract complete description entries

        Returns:
            List of dictionaries with all species information
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        descriptions = []

        # Split by description headers (###)
        sections = re.split(r'^###\s+', content, flags=re.MULTILINE)

        for section in sections[1:]:  # Skip first part (file header)
            lines = section.split('\n')
            if not lines:
                continue

            # Parse header line
            header_match = re.match(r'(.+?)\s+\((.+?)\)', lines[0])
            if not header_match:
                continue

            scientific_name = header_match.group(1).strip()
            common_name = header_match.group(2).strip()

            # Extract metadata badges
            family = None
            status = None
            plant_type = None

            # Extract description and metadata
            description_lines = []
            synonyms = None
            flowering = None
            validation = None

            for line in lines[1:]:
                line = line.strip()

                # Parse badges
                if line.startswith('**Family:**'):
                    family_match = re.search(r'\*\*Family:\*\*\s*(.+?)(?:\s*\||$)', line)
                    if family_match:
                        family = family_match.group(1).strip()

                    type_match = re.search(r'\*\*Type:\*\*\s*(.+?)(?:\s*\||$)', line)
                    if type_match:
                        plant_type = type_match.group(1).strip()

                # Skip to next if separator found
                elif line == '---':
                    break

                # Metadata
                elif line.startswith('**Synonyms:**'):
                    synonyms = line.replace('**Synonyms:**', '').strip()
                elif line.startswith('**Flowering:**'):
                    flowering = line.replace('**Flowering:**', '').strip()
                elif line.startswith('**Validation:**'):
                    validation = line.replace('**Validation:**', '').strip()

                # Description text
                elif line and not line.startswith('**'):
                    description_lines.append(line)

            descriptions.append({
                'scientific_name': scientific_name,
                'common_name': common_name,
                'family': family,
                'plant_type': plant_type,
                'description': ' '.join(description_lines),
                'synonyms': synonyms,
                'flowering': flowering,
                'validation': validation,
            })

        return descriptions


def generate_spot_check_report(samples: List[Dict[str, Any]],
                               source_records: Dict[str, Any],
                               output_file: str):
    """Generate spot check review document"""

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Spot Check Review\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Sample Size:** {len(samples)}\n\n")
        f.write("---\n\n")

        f.write("## Instructions\n\n")
        f.write("Review each description below and check for:\n\n")
        f.write("1. **Accuracy**: Does description match source data?\n")
        f.write("2. **Completeness**: Are all key features included?\n")
        f.write("3. **Language**: Is language objective and factual?\n")
        f.write("4. **Technical Terms**: Do technical terms come from Jepson?\n")
        f.write("5. **Citations**: Are external sources properly cited?\n\n")
        f.write("Mark any issues in the 'Review Notes' section for each species.\n\n")
        f.write("---\n\n")

        # Generate review entry for each sample
        for i, sample in enumerate(samples, 1):
            scientific_name = sample['scientific_name']

            f.write(f"## {i}. {scientific_name}\n\n")

            # Generated description
            f.write("### Generated Description\n\n")
            f.write(f"> {sample['description']}\n\n")

            # Source data (if available)
            source = source_records.get(scientific_name)
            if source:
                f.write("### Source Data\n\n")

                f.write("**Taxonomic Information:**\n")
                f.write(f"- Full name: {source.full_name}\n")
                f.write(f"- Family: {source.family or 'N/A'}\n")
                f.write(f"- Common name(s): {source.common_name_1 or 'N/A'}")
                if source.common_name_2:
                    f.write(f", {source.common_name_2}")
                f.write("\n\n")

                if source.jepson_description:
                    f.write("**Jepson Description:**\n")
                    f.write(f"> {source.jepson_description}\n\n")

                if source.counties:
                    f.write("**Distribution:**\n")
                    f.write(f"- Counties: {', '.join(source.counties[:5])}")
                    if len(source.counties) > 5:
                        f.write(f" (and {len(source.counties) - 5} more)")
                    f.write("\n")

                if source.elevation_range:
                    f.write(f"- Elevation: {source.elevation_range}\n")

                if source.habitat:
                    f.write(f"- Habitat: {source.habitat}\n")

                f.write("\n")

                if source.distribution_outside_of_california:
                    f.write("**External Distribution:**\n")
                    f.write(f"> {source.distribution_outside_of_california}\n\n")

                if source.jepson_eflora_other_notes:
                    f.write("**Jepson Notes:**\n")
                    f.write(f"> {source.jepson_eflora_other_notes}\n\n")

                if source.synonyms:
                    f.write(f"**Synonyms:** {', '.join(source.synonyms)}\n\n")

            else:
                f.write("### Source Data\n\n")
                f.write("*Source data not available for comparison*\n\n")

            # Review checklist
            f.write("### Review Checklist\n\n")
            f.write("- [ ] Accuracy: Description matches source data\n")
            f.write("- [ ] Completeness: All key features included\n")
            f.write("- [ ] Language: Objective and factual\n")
            f.write("- [ ] Technical terms: From Jepson source\n")
            f.write("- [ ] Citations: External sources properly cited\n")
            f.write("- [ ] Measurements: Include units and operators\n\n")

            # Review notes section
            f.write("### Review Notes\n\n")
            f.write("*(Add any issues, concerns, or suggestions here)*\n\n")

            f.write("---\n\n")

        # Summary section
        f.write("## Review Summary\n\n")
        f.write("After reviewing all samples, complete this summary:\n\n")
        f.write(f"- **Total Reviewed:** {len(samples)}\n")
        f.write("- **Approved:** ___ \n")
        f.write("- **Needs Revision:** ___ \n")
        f.write("- **Rejected:** ___ \n\n")

        f.write("### Overall Assessment\n\n")
        f.write("*(Provide overall assessment of description quality)*\n\n")

        f.write("### Common Issues Found\n\n")
        f.write("*(List any patterns or common issues across samples)*\n\n")

        f.write("### Recommendations\n\n")
        f.write("*(Provide recommendations for improving description generation)*\n\n")

    print(f"Spot check report written to {output_file}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Generate random sample of descriptions for human review',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate sample of 100 descriptions
  python scripts/spot_check.py output.md --sample-size 100 --output review.md

  # Generate sample with source data comparison
  python scripts/spot_check.py output.md --source input.csv --sample-size 50

  # Generate sample from specific families
  python scripts/spot_check.py output.md --filter-family Pinaceae --sample-size 20
        """
    )

    parser.add_argument('input', help='Input markdown file with generated descriptions')
    parser.add_argument('--source',
                       help='Source CSV file for comparison')
    parser.add_argument('--output', default='spot_check_review.md',
                       help='Output review file (default: spot_check_review.md)')
    parser.add_argument('--sample-size', type=int, default=100,
                       help='Number of descriptions to sample (default: 100)')
    parser.add_argument('--seed', type=int,
                       help='Random seed for reproducible sampling')
    parser.add_argument('--filter-family',
                       help='Only sample from specified family')
    parser.add_argument('--filter-genus',
                       help='Only sample from specified genus')

    args = parser.parse_args()

    # Set random seed if provided
    if args.seed:
        random.seed(args.seed)

    print(f"Reading descriptions from {args.input}...")

    # Parse descriptions
    parser_md = MarkdownParser()
    descriptions = parser_md.parse_file(args.input)
    print(f"Found {len(descriptions)} descriptions")

    # Load source data if provided
    source_records = {}
    if args.source:
        print(f"Loading source data from {args.source}...")
        db = SpeciesDatabase()
        records = db.load_species_data(args.source)
        source_records = {r.full_name: r for r in records}
        print(f"Loaded {len(source_records)} source records")

    # Apply filters
    filtered = descriptions
    if args.filter_family:
        filtered = [d for d in filtered if d.get('family') == args.filter_family]
        print(f"Filtered to {len(filtered)} descriptions in family {args.filter_family}")

    if args.filter_genus:
        filtered = [d for d in filtered
                   if d['scientific_name'].split()[0] == args.filter_genus]
        print(f"Filtered to {len(filtered)} descriptions in genus {args.filter_genus}")

    # Sample
    sample_size = min(args.sample_size, len(filtered))
    samples = random.sample(filtered, sample_size)
    print(f"Selected {sample_size} random samples")

    # Generate report
    print(f"Generating spot check report...")
    generate_spot_check_report(samples, source_records, args.output)

    print("\n" + "="*60)
    print(f"Spot check review ready!")
    print(f"Review {sample_size} descriptions in {args.output}")
    print("="*60)


if __name__ == '__main__':
    main()
