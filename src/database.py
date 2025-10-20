"""Database handler for loading and processing species data

This module loads species data from CSV files, merges multi-column fields
(counties, synonyms), and handles batch processing.
"""

import pandas as pd
import logging
from typing import List, Optional, Iterator, Dict, Any
from pathlib import Path

from . import SpeciesRecord

logger = logging.getLogger(__name__)


class SpeciesDatabase:
    """Handler for loading and processing species data from CSV"""

    def __init__(self, config_path: str = None):
        """
        Initialize database handler

        Args:
            config_path: Path to config.yaml file
        """
        self.config = self._load_config(config_path)
        self.data = None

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

    def load_species_data(self, filepath: str) -> List[SpeciesRecord]:
        """
        Load species data from CSV file

        Args:
            filepath: Path to CSV file

        Returns:
            List of SpeciesRecord objects
        """
        try:
            logger.info(f"Loading species data from {filepath}")

            # Read CSV with pandas
            # Try different encodings if UTF-8 fails
            encodings = ['utf-8', 'latin-1', 'cp1252']
            df = None

            for encoding in encodings:
                try:
                    df = pd.read_csv(
                        filepath,
                        encoding=encoding,
                        low_memory=False,
                        quotechar='"',
                        on_bad_lines='warn'
                    )
                    logger.info(f"Successfully loaded data with {encoding} encoding")
                    break
                except (UnicodeDecodeError, pd.errors.ParserError):
                    continue

            if df is None:
                raise ValueError(f"Could not load file with any supported encoding")

            logger.info(f"Loaded {len(df)} records from CSV")

            # Convert to SpeciesRecord objects
            records = []
            for idx, row in df.iterrows():
                try:
                    record = self._row_to_record(row)
                    records.append(record)
                except Exception as e:
                    logger.warning(f"Error processing row {idx}: {e}")
                    continue

            logger.info(f"Successfully processed {len(records)} records")
            self.data = records
            return records

        except Exception as e:
            logger.error(f"Error loading species data: {e}")
            raise

    def _row_to_record(self, row: pd.Series) -> SpeciesRecord:
        """
        Convert a DataFrame row to a SpeciesRecord

        Args:
            row: DataFrame row

        Returns:
            SpeciesRecord object
        """
        # Helper to get value or None
        def get_val(key):
            val = row.get(key)
            if pd.isna(val) or val == '':
                return None
            return str(val).strip()

        # Merge county columns
        counties = self.merge_county_columns(row)

        # Merge synonym columns
        synonyms = self.merge_synonym_columns(row)

        # Create record
        record = SpeciesRecord(
            full_name=get_val('full_name') or f"{get_val('genus')} {get_val('species')}",
            genus=get_val('genus') or '',
            species=get_val('species') or '',
            variety=get_val('variety'),
            common_name_1=get_val('common_name_1'),
            common_name_2=get_val('common_name_2'),
            family=get_val('family'),
            plant_type=get_val('plant_type'),
            native=get_val('native'),
            monocot_dicot=get_val('monocot_dicot'),
            california_rare_plant_rank=get_val('california_rare_plant_rank'),
            global_rank=get_val('global_rank'),
            state_rank=get_val('state_rank'),
            federal_listing_status=get_val('federal_listing_status'),
            state_listing_status=get_val('state_listing_status'),
            counties=counties,
            elevation_range=get_val('elevation_range'),
            habitat=get_val('habitat'),
            distribution_outside_of_california=get_val('distribution_outside_of_california'),
            bioregional_distributions=get_val('bioregional_distributions'),
            jepson_description=get_val('jepson_description'),
            jepson_eflora_other_notes=get_val('jepson_eflora_other_notes'),
            synonyms=synonyms,
            usace_wetland_status=get_val('usace_wetland_status'),
            flowering_time=get_val('flowering_time'),
            ipc_listed_weed=get_val('ipc_listed_weed'),
        )

        return record

    def merge_county_columns(self, row: pd.Series) -> List[str]:
        """
        Merge counties_1 through counties_58 into single list

        Args:
            row: DataFrame row

        Returns:
            List of county names
        """
        counties = []

        for i in range(1, 59):
            col_name = f'counties_{i}'
            if col_name in row:
                val = row[col_name]
                if pd.notna(val) and str(val).strip() != '':
                    county = str(val).strip()
                    if county not in counties:  # Avoid duplicates
                        counties.append(county)

        return counties

    def merge_synonym_columns(self, row: pd.Series) -> List[str]:
        """
        Merge synonyms_1 through synonyms_20 into single list

        Args:
            row: DataFrame row

        Returns:
            List of synonyms
        """
        synonyms = []

        for i in range(1, 21):
            col_name = f'synonyms_{i}'
            if col_name in row:
                val = row[col_name]
                if pd.notna(val) and str(val).strip() != '':
                    synonym = str(val).strip()
                    if synonym not in synonyms:  # Avoid duplicates
                        synonyms.append(synonym)

        return synonyms

    def process_batch(self, start: int, end: int) -> List[SpeciesRecord]:
        """
        Process specific batch of records

        Args:
            start: Start index (inclusive)
            end: End index (exclusive)

        Returns:
            List of SpeciesRecord objects in range
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_species_data() first.")

        return self.data[start:end]

    def iter_batches(self, batch_size: int = 100) -> Iterator[List[SpeciesRecord]]:
        """
        Iterate over data in batches

        Args:
            batch_size: Number of records per batch

        Yields:
            Lists of SpeciesRecord objects
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_species_data() first.")

        total = len(self.data)
        for i in range(0, total, batch_size):
            yield self.data[i:i + batch_size]

    def get_record_count(self) -> int:
        """Get total number of records loaded"""
        return len(self.data) if self.data else 0

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about loaded data

        Returns:
            Dictionary with statistics
        """
        if not self.data:
            return {}

        stats = {
            'total_records': len(self.data),
            'families': len(set(r.family for r in self.data if r.family)),
            'genera': len(set(r.genus for r in self.data)),
            'species': len(self.data),
            'with_jepson_description': sum(1 for r in self.data if r.jepson_description),
            'with_county_data': sum(1 for r in self.data if r.counties),
            'with_elevation_data': sum(1 for r in self.data if r.elevation_range),
            'with_habitat_data': sum(1 for r in self.data if r.habitat),
            'native': sum(1 for r in self.data if r.native and 'native' in r.native.lower()),
            'introduced': sum(1 for r in self.data if r.native and 'introduced' in r.native.lower()),
        }

        return stats

    def filter_records(self, **kwargs) -> List[SpeciesRecord]:
        """
        Filter records by various criteria

        Args:
            **kwargs: Field names and values to filter by
                     (e.g., genus='Pinus', family='Pinaceae')

        Returns:
            Filtered list of SpeciesRecord objects
        """
        if not self.data:
            return []

        filtered = self.data

        for field, value in kwargs.items():
            if value is not None:
                filtered = [
                    r for r in filtered
                    if getattr(r, field, None) == value
                ]

        return filtered

    def get_families(self) -> List[str]:
        """Get sorted list of unique families"""
        if not self.data:
            return []

        families = set(r.family for r in self.data if r.family)
        return sorted(families)

    def get_genera(self, family: Optional[str] = None) -> List[str]:
        """
        Get sorted list of unique genera, optionally filtered by family

        Args:
            family: Optional family name to filter by

        Returns:
            Sorted list of genus names
        """
        if not self.data:
            return []

        if family:
            genera = set(r.genus for r in self.data if r.family == family and r.genus)
        else:
            genera = set(r.genus for r in self.data if r.genus)

        return sorted(genera)


def load_species_data(filepath: str, config_path: str = None) -> List[SpeciesRecord]:
    """
    Convenience function to load species data

    Args:
        filepath: Path to CSV file
        config_path: Optional path to config file

    Returns:
        List of SpeciesRecord objects
    """
    db = SpeciesDatabase(config_path)
    return db.load_species_data(filepath)


# Example usage
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m src.database <csv_file>")
        sys.exit(1)

    csv_file = sys.argv[1]

    db = SpeciesDatabase()
    records = db.load_species_data(csv_file)

    print(f"\nLoaded {len(records)} species records")
    print("\nStatistics:")
    stats = db.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    print("\nSample records:")
    for record in records[:3]:
        print(f"  - {record.full_name} ({record.family})")
        if record.counties:
            print(f"    Counties: {', '.join(record.counties[:3])}{'...' if len(record.counties) > 3 else ''}")
