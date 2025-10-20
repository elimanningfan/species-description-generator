"""Tests for output formatter"""

import pytest
from pathlib import Path
from src.formatter import DescriptionFormatter, format_description
from src import SpeciesRecord, SpeciesDescription


class TestDescriptionFormatter:
    """Test suite for DescriptionFormatter class"""

    def setup_method(self):
        """Set up test fixtures"""
        self.formatter = DescriptionFormatter()

        # Create test record and description
        self.test_record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            variety=None,
            common_name_1="Jeffrey pine",
            family="Pinaceae",
            plant_type="tree",
            native="native",
            california_rare_plant_rank=None,
            federal_listing_status=None,
            state_listing_status=None,
            counties=["Siskiyou", "Shasta"],
            elevation_range="1000-2500 m",
            synonyms=["Pinus ponderosa var. jeffreyi"],
            flowering_time="May-August",
        )

        self.test_description = SpeciesDescription(
            record=self.test_record,
            description_text="Pinus jeffreyi has a trunk less than 75 m tall. This species occurs in Siskiyou County.",
            validation_passed=True,
        )

    def test_format_description(self):
        """Test formatting a single description"""
        formatted = self.formatter.format_description(self.test_description)

        assert len(formatted) > 0
        assert "Pinus jeffreyi" in formatted
        assert "Jeffrey pine" in formatted
        assert "Pinaceae" in formatted

    def test_create_header(self):
        """Test creating header with badges"""
        header = self.formatter.create_header(self.test_description)

        assert "### Pinus jeffreyi" in header
        assert "Jeffrey pine" in header
        assert "**Family:**" in header
        assert "Pinaceae" in header
        assert "**Type:**" in header
        assert "tree" in header

    def test_create_header_with_variety(self):
        """Test header creation with variety"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi var. subsp",
            genus="Pinus",
            species="jeffreyi",
            variety="subsp",
            common_name_1="Jeffrey pine",
            family="Pinaceae",
        )

        description = SpeciesDescription(
            record=record,
            description_text="Test",
            validation_passed=True,
        )

        header = self.formatter.create_header(description)

        assert "var. subsp" in header

    def test_create_header_with_conservation_status(self):
        """Test header with conservation status"""
        record = SpeciesRecord(
            full_name="Test species",
            genus="Test",
            species="species",
            common_name_1="Test",
            family="Testaceae",
            california_rare_plant_rank="1B.1",
            federal_listing_status="Endangered",
        )

        description = SpeciesDescription(
            record=record,
            description_text="Test",
            validation_passed=True,
        )

        header = self.formatter.create_header(description)

        assert "CRPR 1B.1" in header
        assert "Federal: Endangered" in header

    def test_create_metadata(self):
        """Test creating metadata section"""
        metadata = self.formatter.create_metadata(self.test_description)

        assert len(metadata) > 0
        assert "**Synonyms:**" in metadata
        assert "Pinus ponderosa var. jeffreyi" in metadata
        assert "**Flowering:**" in metadata
        assert "May-August" in metadata
        assert "**Validation:**" in metadata

    def test_metadata_with_validation_passed(self):
        """Test metadata shows validation passed"""
        metadata = self.formatter.create_metadata(self.test_description)

        assert "✓" in metadata

    def test_metadata_with_validation_failed(self):
        """Test metadata shows validation failed"""
        failed_description = SpeciesDescription(
            record=self.test_record,
            description_text="Test",
            validation_passed=False,
        )

        metadata = self.formatter.create_metadata(failed_description)

        assert "✗" in metadata

    def test_compile_batch(self, tmp_path):
        """Test writing batch of descriptions to file"""
        descriptions = [
            self.test_description,
            SpeciesDescription(
                record=SpeciesRecord(
                    full_name="Quercus kelloggii",
                    genus="Quercus",
                    species="kelloggii",
                    common_name_1="California black oak",
                    family="Fagaceae",
                ),
                description_text="Quercus kelloggii is a tree.",
                validation_passed=True,
            )
        ]

        output_file = tmp_path / "test_output.md"
        self.formatter.compile_batch(descriptions, str(output_file))

        # Check file was created
        assert output_file.exists()

        # Check content
        content = output_file.read_text()
        assert "Pinus jeffreyi" in content
        assert "Quercus kelloggii" in content
        assert "# Species Descriptions" in content

    def test_compile_batch_append_mode(self, tmp_path):
        """Test appending to existing file"""
        output_file = tmp_path / "test_output.md"

        # Write first batch
        self.formatter.compile_batch([self.test_description], str(output_file), mode='w')

        # Append second batch
        second_description = SpeciesDescription(
            record=SpeciesRecord(
                full_name="Quercus kelloggii",
                genus="Quercus",
                species="kelloggii",
                common_name_1="California black oak",
                family="Fagaceae",
            ),
            description_text="Quercus kelloggii is a tree.",
            validation_passed=True,
        )

        self.formatter.compile_batch([second_description], str(output_file), mode='a')

        # Check both are present
        content = output_file.read_text()
        assert "Pinus jeffreyi" in content
        assert "Quercus kelloggii" in content

    def test_compile_by_family(self, tmp_path):
        """Test writing descriptions grouped by family"""
        descriptions = [
            self.test_description,
            SpeciesDescription(
                record=SpeciesRecord(
                    full_name="Abies concolor",
                    genus="Abies",
                    species="concolor",
                    common_name_1="White fir",
                    family="Pinaceae",
                ),
                description_text="Abies concolor is a tree.",
                validation_passed=True,
            ),
            SpeciesDescription(
                record=SpeciesRecord(
                    full_name="Quercus kelloggii",
                    genus="Quercus",
                    species="kelloggii",
                    common_name_1="California black oak",
                    family="Fagaceae",
                ),
                description_text="Quercus kelloggii is a tree.",
                validation_passed=True,
            )
        ]

        output_dir = tmp_path / "by_family"
        self.formatter.compile_by_family(descriptions, str(output_dir))

        # Check files were created
        pinaceae_file = output_dir / "Pinaceae.md"
        fagaceae_file = output_dir / "Fagaceae.md"

        assert pinaceae_file.exists()
        assert fagaceae_file.exists()

        # Check content
        pinaceae_content = pinaceae_file.read_text()
        assert "Pinus jeffreyi" in pinaceae_content
        assert "Abies concolor" in pinaceae_content
        assert "Quercus kelloggii" not in pinaceae_content

    def test_compile_by_genus(self, tmp_path):
        """Test writing descriptions grouped by genus"""
        descriptions = [
            self.test_description,
            SpeciesDescription(
                record=SpeciesRecord(
                    full_name="Pinus lambertiana",
                    genus="Pinus",
                    species="lambertiana",
                    common_name_1="Sugar pine",
                    family="Pinaceae",
                ),
                description_text="Pinus lambertiana is a tree.",
                validation_passed=True,
            ),
            SpeciesDescription(
                record=SpeciesRecord(
                    full_name="Quercus kelloggii",
                    genus="Quercus",
                    species="kelloggii",
                    common_name_1="California black oak",
                    family="Fagaceae",
                ),
                description_text="Quercus kelloggii is a tree.",
                validation_passed=True,
            )
        ]

        output_dir = tmp_path / "by_genus"
        self.formatter.compile_by_genus(descriptions, str(output_dir))

        # Check files were created
        pinus_file = output_dir / "Pinus.md"
        quercus_file = output_dir / "Quercus.md"

        assert pinus_file.exists()
        assert quercus_file.exists()

        # Check content
        pinus_content = pinus_file.read_text()
        assert "Pinus jeffreyi" in pinus_content
        assert "Pinus lambertiana" in pinus_content

    def test_generate_summary_statistics(self):
        """Test generating summary statistics"""
        descriptions = [
            self.test_description,
            SpeciesDescription(
                record=SpeciesRecord(
                    full_name="Quercus kelloggii",
                    genus="Quercus",
                    species="kelloggii",
                    family="Fagaceae",
                    plant_type="tree",
                ),
                description_text="Test description here.",
                validation_passed=True,
            ),
            SpeciesDescription(
                record=SpeciesRecord(
                    full_name="Arctostaphylos viscida",
                    genus="Arctostaphylos",
                    species="viscida",
                    family="Ericaceae",
                    plant_type="shrub",
                ),
                description_text="Another test.",
                validation_passed=False,
            )
        ]

        summary = self.formatter.generate_summary_statistics(descriptions)

        assert "Total Descriptions:" in summary
        assert "3" in summary
        assert "Validation:" in summary
        assert "Families:" in summary
        assert "Plant Types:" in summary

    def test_write_summary(self, tmp_path):
        """Test writing summary to file"""
        descriptions = [self.test_description]

        summary_file = tmp_path / "summary.md"
        self.formatter.write_summary(descriptions, str(summary_file))

        assert summary_file.exists()

        content = summary_file.read_text()
        assert "# Generation Summary" in content
        assert "Total Descriptions:" in content

    def test_format_with_no_common_name(self):
        """Test formatting when no common name available"""
        record = SpeciesRecord(
            full_name="Unknown species",
            genus="Unknown",
            species="species",
            common_name_1=None,
            family="Unknownaceae",
        )

        description = SpeciesDescription(
            record=record,
            description_text="Test",
            validation_passed=True,
        )

        formatted = self.formatter.format_description(description)

        assert "No common name" in formatted

    def test_convenience_function(self):
        """Test convenience function"""
        formatted = format_description(self.test_description)

        assert len(formatted) > 0
        assert "Pinus jeffreyi" in formatted


class TestEdgeCases:
    """Test edge cases and error handling"""

    def setup_method(self):
        """Set up test fixtures"""
        self.formatter = DescriptionFormatter()

    def test_empty_description_text(self):
        """Test handling of empty description text"""
        record = SpeciesRecord(
            full_name="Test species",
            genus="Test",
            species="species",
            common_name_1="Test",
            family="Testaceae",
        )

        description = SpeciesDescription(
            record=record,
            description_text="",
            validation_passed=False,
        )

        formatted = self.formatter.format_description(description)

        # Should still create header
        assert "Test species" in formatted

    def test_special_characters_in_names(self):
        """Test handling special characters in names"""
        record = SpeciesRecord(
            full_name="Genus sp. × hybrid",
            genus="Genus",
            species="sp. × hybrid",
            common_name_1="Special-name",
            family="Testaceae",
        )

        description = SpeciesDescription(
            record=record,
            description_text="Test",
            validation_passed=True,
        )

        formatted = self.formatter.format_description(description)

        # Should handle special characters
        assert "×" in formatted or "hybrid" in formatted


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
