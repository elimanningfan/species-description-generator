#!/usr/bin/env python3
"""
Generate species descriptions from CSV input

This script is the main entry point for generating descriptions.
It loads species data, generates descriptions, validates them, and writes output.
"""

import sys
import logging
import argparse
from pathlib import Path
from datetime import datetime
import json

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import SpeciesDatabase
from src.generator import DescriptionGenerator
from src.educational_generator import EducationalGenerator
from src.formatter import DescriptionFormatter
from src.validator import DescriptionValidator
from tqdm import tqdm


# Configure logging
def setup_logging(log_file: str = None, verbose: bool = False):
    """Setup logging configuration"""
    level = logging.DEBUG if verbose else logging.INFO

    handlers = [logging.StreamHandler()]
    if log_file:
        handlers.append(logging.FileHandler(log_file))

    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )


class CheckpointManager:
    """Manage checkpoints for resuming generation"""

    def __init__(self, checkpoint_file: str):
        self.checkpoint_file = Path(checkpoint_file)
        self.data = {
            'last_processed': 0,
            'total_processed': 0,
            'timestamp': None,
        }
        self.load()

    def load(self):
        """Load checkpoint data"""
        if self.checkpoint_file.exists():
            try:
                with open(self.checkpoint_file, 'r') as f:
                    self.data = json.load(f)
                logging.info(f"Loaded checkpoint: {self.data['total_processed']} records processed")
            except Exception as e:
                logging.warning(f"Could not load checkpoint: {e}")

    def save(self, last_processed: int, total_processed: int):
        """Save checkpoint data"""
        self.data['last_processed'] = last_processed
        self.data['total_processed'] = total_processed
        self.data['timestamp'] = datetime.now().isoformat()

        try:
            with open(self.checkpoint_file, 'w') as f:
                json.dump(self.data, f, indent=2)
        except Exception as e:
            logging.error(f"Could not save checkpoint: {e}")

    def get_resume_point(self) -> int:
        """Get the index to resume from"""
        return self.data.get('last_processed', 0)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Generate species descriptions from SpeciesListPro CSV data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate all descriptions (technical mode)
  python scripts/generate_all.py input.csv output.md

  # Generate educational (field-guide) descriptions
  python scripts/generate_all.py input.csv output.md --educational

  # Generate with batch size
  python scripts/generate_all.py input.csv output.md --batch-size 100

  # Validate only (no output)
  python scripts/generate_all.py input.csv --validate-only

  # Resume from checkpoint
  python scripts/generate_all.py input.csv output.md --resume

  # Generate specific range
  python scripts/generate_all.py input.csv output.md --start 0 --end 1000

  # Generate by family
  python scripts/generate_all.py input.csv --output-dir output/ --by-family
        """
    )

    parser.add_argument('input', help='Input CSV file')
    parser.add_argument('output', nargs='?', help='Output markdown file (or directory if --output-dir)')
    parser.add_argument('--batch-size', type=int, default=100,
                       help='Number of records to process per batch (default: 100)')
    parser.add_argument('--start', type=int, default=0,
                       help='Start index (default: 0)')
    parser.add_argument('--end', type=int,
                       help='End index (default: all records)')
    parser.add_argument('--resume', action='store_true',
                       help='Resume from last checkpoint')
    parser.add_argument('--checkpoint-file', default='.checkpoint.json',
                       help='Checkpoint file path (default: .checkpoint.json)')
    parser.add_argument('--checkpoint-interval', type=int, default=500,
                       help='Save checkpoint every N records (default: 500)')
    parser.add_argument('--validate-only', action='store_true',
                       help='Validate only, do not write output')
    parser.add_argument('--by-family', action='store_true',
                       help='Output separate files by family')
    parser.add_argument('--by-genus', action='store_true',
                       help='Output separate files by genus')
    parser.add_argument('--output-dir',
                       help='Output directory (for --by-family or --by-genus)')
    parser.add_argument('--summary',
                       help='Write summary statistics to file')
    parser.add_argument('--educational', action='store_true',
                       help='Generate educational (field-guide) style descriptions instead of technical')
    parser.add_argument('--config',
                       help='Path to config.yaml file')
    parser.add_argument('--log-file',
                       help='Log file path')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Verbose logging')

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.log_file, args.verbose)
    logger = logging.getLogger(__name__)

    # Validate arguments
    if not args.validate_only and not args.output and not args.output_dir:
        parser.error("Output file or --output-dir required (unless --validate-only)")

    if (args.by_family or args.by_genus) and not args.output_dir:
        parser.error("--output-dir required with --by-family or --by-genus")

    # Initialize components
    logger.info("Initializing components...")
    db = SpeciesDatabase(args.config)

    # Choose generator based on mode
    if args.educational:
        logger.info("Using educational (field-guide) generator")
        generator = EducationalGenerator()
    else:
        logger.info("Using technical (consulting) generator")
        generator = DescriptionGenerator(args.config)

    formatter = DescriptionFormatter(args.config)

    # Load data
    logger.info(f"Loading data from {args.input}...")
    records = db.load_species_data(args.input)
    total_records = len(records)
    logger.info(f"Loaded {total_records} records")

    # Print statistics
    stats = db.get_statistics()
    logger.info(f"Statistics: {stats['families']} families, {stats['genera']} genera")

    # Determine processing range
    start_idx = args.start
    end_idx = args.end or total_records

    # Handle resume
    checkpoint = None
    if args.resume:
        checkpoint = CheckpointManager(args.checkpoint_file)
        resume_point = checkpoint.get_resume_point()
        if resume_point > start_idx:
            start_idx = resume_point
            logger.info(f"Resuming from record {start_idx}")

    # Adjust for specified range
    records_to_process = records[start_idx:end_idx]
    logger.info(f"Processing records {start_idx} to {end_idx} ({len(records_to_process)} records)")

    # Process records
    all_descriptions = []
    validation_stats = {
        'total': 0,
        'passed': 0,
        'failed': 0,
        'errors': [],
    }

    logger.info("Generating descriptions...")

    # Process in batches with progress bar
    batch_size = args.batch_size
    current_idx = start_idx

    with tqdm(total=len(records_to_process), desc="Generating") as pbar:
        for i in range(0, len(records_to_process), batch_size):
            batch = records_to_process[i:i + batch_size]

            # Generate descriptions for batch
            descriptions = generator.generate_batch(batch)
            all_descriptions.extend(descriptions)

            # Update validation stats
            for desc in descriptions:
                validation_stats['total'] += 1
                if desc.validation_passed:
                    validation_stats['passed'] += 1
                else:
                    validation_stats['failed'] += 1
                    validation_stats['errors'].append({
                        'species': desc.record.full_name,
                        'text': desc.description_text[:100] + '...' if len(desc.description_text) > 100 else desc.description_text
                    })

            # Write batch to output (if not validate-only)
            if not args.validate_only:
                if args.by_family and args.output_dir:
                    # Write by family (will be done at end)
                    pass
                elif args.by_genus and args.output_dir:
                    # Write by genus (will be done at end)
                    pass
                elif args.output:
                    # Append to single file
                    mode = 'w' if i == 0 and not args.resume else 'a'
                    formatter.compile_batch(descriptions, args.output, mode=mode)

            # Update progress
            current_idx += len(batch)
            pbar.update(len(batch))

            # Save checkpoint
            if checkpoint and (current_idx - start_idx) % args.checkpoint_interval == 0:
                checkpoint.save(current_idx, validation_stats['total'])

    # Write grouped output if requested
    if not args.validate_only:
        if args.by_family and args.output_dir:
            logger.info(f"Writing descriptions by family to {args.output_dir}...")
            formatter.compile_by_family(all_descriptions, args.output_dir)
        elif args.by_genus and args.output_dir:
            logger.info(f"Writing descriptions by genus to {args.output_dir}...")
            formatter.compile_by_genus(all_descriptions, args.output_dir)

    # Write summary
    if args.summary or args.validate_only:
        summary_file = args.summary or 'summary.md'
        logger.info(f"Writing summary to {summary_file}...")
        formatter.write_summary(all_descriptions, summary_file)

    # Print validation results
    logger.info("\n" + "="*60)
    logger.info("GENERATION COMPLETE")
    logger.info("="*60)
    logger.info(f"Total records processed: {validation_stats['total']}")
    logger.info(f"Validation passed: {validation_stats['passed']} ({validation_stats['passed']/validation_stats['total']*100:.1f}%)")
    logger.info(f"Validation failed: {validation_stats['failed']}")

    if validation_stats['failed'] > 0:
        logger.warning(f"\n{validation_stats['failed']} descriptions failed validation:")
        for err in validation_stats['errors'][:10]:  # Show first 10
            logger.warning(f"  - {err['species']}")
        if len(validation_stats['errors']) > 10:
            logger.warning(f"  ... and {len(validation_stats['errors']) - 10} more")

    # Clean up checkpoint on successful completion
    if checkpoint and not args.validate_only:
        try:
            Path(args.checkpoint_file).unlink()
            logger.info("Checkpoint file removed")
        except:
            pass

    # Exit with appropriate code
    sys.exit(0 if validation_stats['failed'] == 0 else 1)


if __name__ == '__main__':
    main()
