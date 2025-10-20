"""Tests for database handler"""

import pytest
import pandas as pd
from pathlib import Path
from src.database import SpeciesDatabase, load_species_data
from src import SpeciesRecord


class TestSpeciesDatabase:
    """Test suite for SpeciesDatabase class"""

    def setup_method(self):
        """Set up test fixtures"""
        self.db = SpeciesDatabase()
        self.sample_csv_path = Path(__file__).parent.parent / 'examples' / 'sample_input.csv'

    def test_load_sample_data(self):
        """Test loading the sample CSV file"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        records = self.db.load_species_data(str(self.sample_csv_path))

        assert len(records) > 0
        assert all(isinstance(r, SpeciesRecord) for r in records)

    def test_row_to_record_conversion(self):
        """Test converting DataFrame row to SpeciesRecord"""
        # Create test row
        test_data = {
            'full_name': 'Pinus jeffreyi',
            'genus': 'Pinus',
            'species': 'jeffreyi',
            'variety': None,
            'common_name_1': 'Jeffrey pine',
            'family': 'Pinaceae',
            'plant_type': 'tree',
            'counties_1': 'Siskiyou',
            'counties_2': 'Shasta',
            'counties_3': None,
            'elevation_range': '1000-2500 m',
        }

        row = pd.Series(test_data)
        record = self.db._row_to_record(row)

        assert record.full_name == 'Pinus jeffreyi'
        assert record.genus == 'Pinus'
        assert record.species == 'jeffreyi'
        assert record.common_name_1 == 'Jeffrey pine'
        assert record.family == 'Pinaceae'

    def test_merge_county_columns(self):
        """Test merging multiple county columns"""
        test_data = {
            'counties_1': 'Siskiyou',
            'counties_2': 'Shasta',
            'counties_3': 'Plumas',
            'counties_4': None,
            'counties_5': '',
        }

        row = pd.Series(test_data)
        counties = self.db.merge_county_columns(row)

        assert len(counties) == 3
        assert 'Siskiyou' in counties
        assert 'Shasta' in counties
        assert 'Plumas' in counties

    def test_merge_county_columns_no_duplicates(self):
        """Test that merge removes duplicates"""
        test_data = {
            'counties_1': 'Siskiyou',
            'counties_2': 'Siskiyou',  # Duplicate
            'counties_3': 'Shasta',
        }

        row = pd.Series(test_data)
        counties = self.db.merge_county_columns(row)

        assert len(counties) == 2
        assert counties.count('Siskiyou') == 1

    def test_merge_synonym_columns(self):
        """Test merging multiple synonym columns"""
        test_data = {
            'synonyms_1': 'Pinus ponderosa var. jeffreyi',
            'synonyms_2': 'Pinus deflexa',
            'synonyms_3': None,
            'synonyms_4': '',
        }

        row = pd.Series(test_data)
        synonyms = self.db.merge_synonym_columns(row)

        assert len(synonyms) == 2
        assert 'Pinus ponderosa var. jeffreyi' in synonyms
        assert 'Pinus deflexa' in synonyms

    def test_process_batch(self):
        """Test processing a batch of records"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        self.db.load_species_data(str(self.sample_csv_path))

        # Process first 2 records
        batch = self.db.process_batch(0, 2)

        assert len(batch) <= 2
        assert all(isinstance(r, SpeciesRecord) for r in batch)

    def test_iter_batches(self):
        """Test iterating over batches"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        self.db.load_species_data(str(self.sample_csv_path))

        batches = list(self.db.iter_batches(batch_size=2))

        assert len(batches) > 0
        for batch in batches:
            assert len(batch) <= 2
            assert all(isinstance(r, SpeciesRecord) for r in batch)

    def test_get_record_count(self):
        """Test getting record count"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        self.db.load_species_data(str(self.sample_csv_path))
        count = self.db.get_record_count()

        assert count > 0
        assert count == len(self.db.data)

    def test_get_statistics(self):
        """Test getting statistics"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        self.db.load_species_data(str(self.sample_csv_path))
        stats = self.db.get_statistics()

        assert 'total_records' in stats
        assert 'families' in stats
        assert 'genera' in stats
        assert stats['total_records'] > 0

    def test_filter_records(self):
        """Test filtering records"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        self.db.load_species_data(str(self.sample_csv_path))

        # Filter by genus
        pinus_records = self.db.filter_records(genus='Pinus')

        assert all(r.genus == 'Pinus' for r in pinus_records)

    def test_get_families(self):
        """Test getting list of families"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        self.db.load_species_data(str(self.sample_csv_path))
        families = self.db.get_families()

        assert len(families) > 0
        assert all(isinstance(f, str) for f in families)
        # Should be sorted
        assert families == sorted(families)

    def test_get_genera(self):
        """Test getting list of genera"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        self.db.load_species_data(str(self.sample_csv_path))
        genera = self.db.get_genera()

        assert len(genera) > 0
        assert all(isinstance(g, str) for g in genera)
        # Should be sorted
        assert genera == sorted(genera)

    def test_get_genera_by_family(self):
        """Test getting genera filtered by family"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        self.db.load_species_data(str(self.sample_csv_path))

        # Get all families first
        families = self.db.get_families()
        if len(families) > 0:
            family = families[0]
            genera = self.db.get_genera(family=family)

            assert len(genera) >= 0
            # All should be from the specified family
            for genus in genera:
                genus_records = self.db.filter_records(genus=genus)
                assert all(r.family == family for r in genus_records if r.family)

    def test_handle_missing_values(self):
        """Test handling of missing/null values"""
        test_data = {
            'full_name': 'Test species',
            'genus': 'Test',
            'species': 'species',
            'variety': None,
            'common_name_1': '',
            'family': pd.NA,
        }

        row = pd.Series(test_data)
        record = self.db._row_to_record(row)

        assert record.variety is None
        assert record.common_name_1 is None
        assert record.family is None

    def test_convenience_function(self):
        """Test convenience function"""
        if not self.sample_csv_path.exists():
            pytest.skip("Sample CSV not found")

        records = load_species_data(str(self.sample_csv_path))

        assert len(records) > 0
        assert all(isinstance(r, SpeciesRecord) for r in records)


class TestEdgeCases:
    """Test edge cases and error handling"""

    def setup_method(self):
        """Set up test fixtures"""
        self.db = SpeciesDatabase()

    def test_empty_csv(self, tmp_path):
        """Test handling of empty CSV"""
        empty_csv = tmp_path / "empty.csv"
        empty_csv.write_text("full_name,genus,species\n")

        records = self.db.load_species_data(str(empty_csv))

        assert len(records) == 0

    def test_invalid_file_path(self):
        """Test handling of invalid file path"""
        with pytest.raises(Exception):
            self.db.load_species_data("/nonexistent/path/to/file.csv")

    def test_process_batch_before_loading(self):
        """Test that process_batch raises error if no data loaded"""
        with pytest.raises(ValueError):
            self.db.process_batch(0, 10)

    def test_iter_batches_before_loading(self):
        """Test that iter_batches raises error if no data loaded"""
        with pytest.raises(ValueError):
            list(self.db.iter_batches())

    def test_empty_county_columns(self):
        """Test handling rows with no county data"""
        test_data = {f'counties_{i}': None for i in range(1, 59)}

        row = pd.Series(test_data)
        counties = self.db.merge_county_columns(row)

        assert len(counties) == 0

    def test_all_whitespace_values(self):
        """Test handling of whitespace-only values"""
        test_data = {
            'full_name': '   ',
            'genus': '\t\t',
            'species': '  \n  ',
            'counties_1': '   ',
        }

        row = pd.Series(test_data)

        # Should treat whitespace as None/empty
        counties = self.db.merge_county_columns(row)
        assert len(counties) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
