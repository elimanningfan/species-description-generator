#!/usr/bin/env python3
"""
Validate a batch of generated descriptions

This script validates descriptions against accuracy rules and generates
a detailed violation report.
"""

import sys
import re
import argparse
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.validator import DescriptionValidator
from src import ValidationSeverity


class MarkdownParser:
    """Parse species descriptions from markdown output"""

    def __init__(self):
        self.description_pattern = re.compile(
            r'^###\s+(.+?)\s+\((.+?)\)\s*$',
            re.MULTILINE
        )

    def parse_file(self, filepath: str) -> List[Dict[str, Any]]:
        """
        Parse markdown file and extract descriptions

        Returns:
            List of dictionaries with species info and description text
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        descriptions = []

        # Split by description headers
        parts = re.split(r'^###\s+', content, flags=re.MULTILINE)

        for part in parts[1:]:  # Skip first part (file header)
            # Extract species name and description
            lines = part.split('\n')
            if not lines:
                continue

            # First line has species name
            header_match = re.match(r'(.+?)\s+\((.+?)\)', lines[0])
            if not header_match:
                continue

            scientific_name = header_match.group(1).strip()
            common_name = header_match.group(2).strip()

            # Find the description text (after badges, before metadata/separator)
            description_text = []
            in_description = False

            for line in lines[1:]:
                line = line.strip()

                # Skip badge line
                if line.startswith('**Family:**'):
                    continue

                # Skip metadata
                if line.startswith('**Synonyms:**') or \
                   line.startswith('**Flowering:**') or \
                   line.startswith('**Wetland') or \
                   line.startswith('**Validation:**'):
                    break

                # Skip separator
                if line == '---':
                    break

                # Collect description text
                if line:
                    description_text.append(line)

            descriptions.append({
                'scientific_name': scientific_name,
                'common_name': common_name,
                'description': ' '.join(description_text),
            })

        return descriptions


def generate_report(validation_results: List[Dict[str, Any]], output_file: str):
    """Generate detailed validation report"""

    total = len(validation_results)
    passed = sum(1 for r in validation_results if r['result'].passed)
    failed = total - passed

    # Collect all violations by type
    violation_types: Dict[str, List[str]] = {
        'prohibited_words': [],
        'prohibited_phrases': [],
        'measurement_issues': [],
        'adjective_issues': [],
        'sentence_count_issues': [],
        'other': [],
    }

    for item in validation_results:
        if not item['result'].passed:
            for issue in item['result'].issues:
                species = item['species']

                if 'prohibited word' in issue.message.lower():
                    violation_types['prohibited_words'].append(
                        f"{species}: {issue.message}"
                    )
                elif 'prohibited phrase' in issue.message.lower():
                    violation_types['prohibited_phrases'].append(
                        f"{species}: {issue.message}"
                    )
                elif 'measurement' in issue.message.lower():
                    violation_types['measurement_issues'].append(
                        f"{species}: {issue.message}"
                    )
                elif 'adjective' in issue.message.lower():
                    violation_types['adjective_issues'].append(
                        f"{species}: {issue.message}"
                    )
                elif 'sentence' in issue.message.lower():
                    violation_types['sentence_count_issues'].append(
                        f"{species}: {issue.message}"
                    )
                else:
                    violation_types['other'].append(
                        f"{species}: {issue.message}"
                    )

    # Write report
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Validation Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")

        # Summary
        f.write("## Summary\n\n")
        f.write(f"- **Total Descriptions:** {total}\n")
        f.write(f"- **Passed Validation:** {passed} ({passed/total*100:.1f}%)\n")
        f.write(f"- **Failed Validation:** {failed} ({failed/total*100:.1f}%)\n")
        f.write("\n")

        # Pass/Fail status
        if passed == total:
            f.write("**✓ All descriptions passed validation!**\n\n")
        elif failed == 0:
            f.write("**⚠ Some warnings, but no critical errors**\n\n")
        else:
            f.write(f"**✗ {failed} descriptions failed validation**\n\n")

        f.write("---\n\n")

        # Violations by type
        f.write("## Violations by Type\n\n")

        for violation_type, violations in violation_types.items():
            if violations:
                type_name = violation_type.replace('_', ' ').title()
                f.write(f"### {type_name} ({len(violations)})\n\n")

                for violation in violations[:20]:  # Limit to first 20
                    f.write(f"- {violation}\n")

                if len(violations) > 20:
                    f.write(f"\n... and {len(violations) - 20} more\n")

                f.write("\n")

        # Species requiring review
        f.write("---\n\n")
        f.write("## Species Requiring Human Review\n\n")

        species_with_errors = [
            item for item in validation_results
            if not item['result'].passed
        ]

        if species_with_errors:
            f.write("The following species have validation issues:\n\n")
            for item in species_with_errors[:50]:  # Limit to first 50
                f.write(f"### {item['species']}\n\n")
                f.write(f"**Description:** {item['description'][:200]}...\n\n")
                f.write("**Issues:**\n")
                for issue in item['result'].issues:
                    icon = "❌" if issue.severity == ValidationSeverity.ERROR else "⚠️"
                    f.write(f"- {icon} {issue.message}\n")
                    if issue.suggestion:
                        f.write(f"  - *Suggestion: {issue.suggestion}*\n")
                f.write("\n")

            if len(species_with_errors) > 50:
                f.write(f"\n... and {len(species_with_errors) - 50} more species with issues\n")
        else:
            f.write("No species require review - all passed validation!\n")

        f.write("\n---\n\n")

        # Recommendations
        f.write("## Recommendations\n\n")

        if violation_types['prohibited_words']:
            f.write("1. **Remove subjective language**: Replace prohibited adjectives with factual descriptions from Jepson\n")

        if violation_types['prohibited_phrases']:
            f.write("2. **Rewrite problematic phrases**: Avoid superlatives and comparative language\n")

        if violation_types['measurement_issues']:
            f.write("3. **Fix measurement formatting**: Ensure all measurements include units and proper operators\n")

        if violation_types['adjective_issues']:
            f.write("4. **Verify descriptive terms**: Ensure adjectives come from source material\n")

        if violation_types['sentence_count_issues']:
            f.write("5. **Adjust description length**: Aim for 3-6 sentences per description\n")

        if failed == 0:
            f.write("**All validation checks passed!** Descriptions are ready for use.\n")

    print(f"Report written to {output_file}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Validate batch of generated species descriptions',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Validate descriptions and generate report
  python scripts/validate_batch.py output.md --report validation_report.md

  # Validate with custom config
  python scripts/validate_batch.py output.md --report report.md --config config.yaml

  # Show only errors (no warnings)
  python scripts/validate_batch.py output.md --errors-only
        """
    )

    parser.add_argument('input', help='Input markdown file with descriptions')
    parser.add_argument('--report', default='validation_report.md',
                       help='Output report file (default: validation_report.md)')
    parser.add_argument('--config',
                       help='Path to config.yaml file')
    parser.add_argument('--errors-only', action='store_true',
                       help='Show only errors, ignore warnings')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose output')

    args = parser.parse_args()

    print(f"Validating descriptions from {args.input}...")

    # Parse markdown file
    parser_md = MarkdownParser()
    descriptions = parser_md.parse_file(args.input)
    print(f"Found {len(descriptions)} descriptions")

    # Initialize validator
    validator = DescriptionValidator(args.config)

    # Validate each description
    validation_results = []

    for desc_data in descriptions:
        result = validator.validate_description(desc_data['description'])

        validation_results.append({
            'species': desc_data['scientific_name'],
            'description': desc_data['description'],
            'result': result,
        })

        if args.verbose:
            status = "✓" if result.passed else "✗"
            print(f"{status} {desc_data['scientific_name']}")

    # Print summary
    total = len(validation_results)
    passed = sum(1 for r in validation_results if r['result'].passed)
    failed = total - passed

    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    print(f"Total descriptions: {total}")
    print(f"Passed: {passed} ({passed/total*100:.1f}%)")
    print(f"Failed: {failed} ({failed/total*100:.1f}%)")
    print("="*60)

    # Generate detailed report
    print(f"\nGenerating detailed report...")
    generate_report(validation_results, args.report)

    # Exit with appropriate code
    sys.exit(0 if failed == 0 else 1)


if __name__ == '__main__':
    main()
