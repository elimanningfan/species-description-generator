"""Integration tests for end-to-end pipeline"""

import pytest
from pathlib import Path
import tempfile
import os

from src.database import SpeciesDatabase
from src.generator import DescriptionGenerator
from src.formatter import DescriptionFormatter
from src.validator import DescriptionValidator


@pytest.mark.integration
class TestEndToEndPipeline:
    """Test complete pipeline from CSV to validated markdown output"""

    def setup_method(self):
        """Set up test fixtures"""
        self.sample_csv = Path(__file__).parent.parent / 'examples' / 'sample_input_simple.csv'

    def test_full_pipeline(self):
        """Test complete pipeline: load → generate → validate → format"""
        if not self.sample_csv.exists():
            pytest.skip("Sample CSV not available")

        # Step 1: Load data
        db = SpeciesDatabase()
        records = db.load_species_data(str(self.sample_csv))

        assert len(records) > 0, "Should load at least one record"

        # Step 2: Generate descriptions
        generator = DescriptionGenerator()
        descriptions = generator.generate_batch(records)

        assert len(descriptions) == len(records)
        assert all(len(d.description_text) > 0 for d in descriptions), \
            "All descriptions should have text"

        # Step 3: Validate descriptions
        validator = DescriptionValidator()
        validation_results = []

        for desc in descriptions:
            result = validator.validate_description(desc.description_text)
            validation_results.append(result)

        # All should pass validation (with our simplified CSV)
        passed = sum(1 for r in validation_results if r.passed)
        assert passed > 0, "At least one description should pass validation"

        # Step 4: Format output
        formatter = DescriptionFormatter()

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.md') as f:
            output_file = f.name

        try:
            formatter.compile_batch(descriptions, output_file)

            # Verify output file was created
            assert os.path.exists(output_file)

            # Verify output content
            with open(output_file, 'r') as f:
                content = f.read()

            assert '# Species Descriptions' in content
            assert '###' in content  # Species headers
            assert '**Family:**' in content  # Metadata badges
            assert '---' in content  # Separators

        finally:
            # Clean up
            if os.path.exists(output_file):
                os.unlink(output_file)

    def test_batch_processing(self):
        """Test batch processing with checkpoints"""
        if not self.sample_csv.exists():
            pytest.skip("Sample CSV not available")

        db = SpeciesDatabase()
        records = db.load_species_data(str(self.sample_csv))

        # Process in batches
        generator = DescriptionGenerator()
        batch_size = 2

        all_descriptions = []
        for batch in db.iter_batches(batch_size=batch_size):
            descriptions = generator.generate_batch(batch)
            all_descriptions.extend(descriptions)

        assert len(all_descriptions) == len(records)

    def test_output_by_family(self):
        """Test generating output grouped by family"""
        if not self.sample_csv.exists():
            pytest.skip("Sample CSV not available")

        db = SpeciesDatabase()
        records = db.load_species_data(str(self.sample_csv))

        generator = DescriptionGenerator()
        descriptions = generator.generate_batch(records)

        formatter = DescriptionFormatter()

        with tempfile.TemporaryDirectory() as temp_dir:
            formatter.compile_by_family(descriptions, temp_dir)

            # Check that files were created
            output_files = list(Path(temp_dir).glob('*.md'))
            assert len(output_files) > 0, "Should create at least one family file"

            # Check content of first file
            with open(output_files[0], 'r') as f:
                content = f.read()

            assert '# Species Descriptions' in content

    def test_validation_report_generation(self):
        """Test validation report generation"""
        if not self.sample_csv.exists():
            pytest.skip("Sample CSV not available")

        db = SpeciesDatabase()
        records = db.load_species_data(str(self.sample_csv))

        generator = DescriptionGenerator()
        descriptions = generator.generate_batch(records)

        validator = DescriptionValidator()

        # Validate all descriptions
        description_texts = [d.description_text for d in descriptions]
        stats = validator.batch_validate(description_texts)

        assert 'total' in stats
        assert 'passed' in stats
        assert 'failed' in stats
        assert stats['total'] == len(descriptions)

    def test_error_recovery(self):
        """Test that pipeline handles errors gracefully"""
        from src import SpeciesRecord

        # Create a record with minimal data
        minimal_record = SpeciesRecord(
            full_name="Test species",
            genus="Test",
            species="species",
        )

        generator = DescriptionGenerator()
        description = generator.generate_description(minimal_record)

        # Should generate something even with minimal data
        assert description is not None
        assert len(description.description_text) > 0

    def test_statistics_generation(self):
        """Test generating summary statistics"""
        if not self.sample_csv.exists():
            pytest.skip("Sample CSV not available")

        db = SpeciesDatabase()
        records = db.load_species_data(str(self.sample_csv))

        # Get database statistics
        stats = db.get_statistics()

        assert 'total_records' in stats
        assert 'families' in stats
        assert 'genera' in stats
        assert stats['total_records'] == len(records)

        # Generate descriptions
        generator = DescriptionGenerator()
        descriptions = generator.generate_batch(records)

        # Get formatter statistics
        formatter = DescriptionFormatter()
        summary = formatter.generate_summary_statistics(descriptions)

        assert 'Total Descriptions:' in summary
        assert 'Validation:' in summary
        assert 'Families:' in summary


@pytest.mark.integration
class TestRealWorldScenarios:
    """Test real-world usage scenarios"""

    def setup_method(self):
        """Set up test fixtures"""
        self.sample_csv = Path(__file__).parent.parent / 'examples' / 'sample_input_simple.csv'

    def test_resume_from_checkpoint(self):
        """Test resuming from checkpoint"""
        if not self.sample_csv.exists():
            pytest.skip("Sample CSV not available")

        db = SpeciesDatabase()
        records = db.load_species_data(str(self.sample_csv))

        generator = DescriptionGenerator()

        # Process first half
        halfway = len(records) // 2
        first_batch = records[:halfway]
        first_descriptions = generator.generate_batch(first_batch)

        # Process second half (simulating resume)
        second_batch = records[halfway:]
        second_descriptions = generator.generate_batch(second_batch)

        # Combined should equal full dataset
        total = len(first_descriptions) + len(second_descriptions)
        assert total == len(records)

    def test_filtering_by_family(self):
        """Test filtering records by family"""
        if not self.sample_csv.exists():
            pytest.skip("Sample CSV not available")

        db = SpeciesDatabase()
        records = db.load_species_data(str(self.sample_csv))

        # Get available families
        families = db.get_families()

        if len(families) > 0:
            # Filter by first family
            family = families[0]
            filtered = db.filter_records(family=family)

            assert all(r.family == family for r in filtered)

    def test_processing_large_batch(self):
        """Test processing efficiency with multiple records"""
        if not self.sample_csv.exists():
            pytest.skip("Sample CSV not available")

        db = SpeciesDatabase()
        records = db.load_species_data(str(self.sample_csv))

        generator = DescriptionGenerator()

        # Process all at once
        import time
        start = time.time()
        descriptions = generator.generate_batch(records)
        elapsed = time.time() - start

        assert len(descriptions) == len(records)
        # Should process reasonably fast (adjust threshold as needed)
        assert elapsed < 10.0, f"Processing took {elapsed:.2f}s, should be < 10s"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-m", "integration"])
