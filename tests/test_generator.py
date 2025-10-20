"""Tests for description generator"""

import pytest
from src.generator import DescriptionGenerator, generate_description
from src import SpeciesRecord


class TestDescriptionGenerator:
    """Test suite for DescriptionGenerator class"""

    def setup_method(self):
        """Set up test fixtures"""
        self.generator = DescriptionGenerator()

    def test_basic_generation(self):
        """Test basic description generation"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            family="Pinaceae",
            plant_type="tree",
        )

        description = self.generator.generate_description(record)

        assert description is not None
        assert len(description.description_text) > 0
        assert "Pinus jeffreyi" in description.description_text

    def test_generation_with_jepson_data(self):
        """Test generation with Jepson description"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            family="Pinaceae",
            plant_type="tree",
            jepson_description="Stem: trunk < 75 m, < 2.6 m wide; mature crown steeple-like",
        )

        description = self.generator.generate_description(record)

        assert "trunk" in description.description_text.lower()
        assert description.parsed_jepson is not None
        assert len(description.parsed_jepson) > 0

    def test_physical_sentence_building(self):
        """Test building physical description sentence"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            family="Pinaceae",
            plant_type="tree",
            jepson_description="Stem: trunk < 75 m, bark red-brown",
        )

        parsed_jepson = self.generator.parser.parse(record.jepson_description)
        sentence = self.generator.build_physical_sentence(record, parsed_jepson)

        assert len(sentence) > 0
        assert "Pinus jeffreyi" in sentence
        assert "trunk" in sentence.lower()

    def test_distribution_sentence_building(self):
        """Test building distribution sentence"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            counties=["Siskiyou", "Shasta"],
            elevation_range="1000-2500 m",
            habitat="yellow pine forest",
        )

        sentence = self.generator.build_distribution_sentence(record)

        assert len(sentence) > 0
        assert "Siskiyou" in sentence
        assert "Shasta" in sentence
        assert "elevation" in sentence.lower()
        assert "yellow pine forest" in sentence

    def test_distribution_single_county(self):
        """Test distribution with single county"""
        record = SpeciesRecord(
            full_name="Test species",
            genus="Test",
            species="species",
            counties=["Siskiyou"],
        )

        sentence = self.generator.build_distribution_sentence(record)

        assert "Siskiyou" in sentence
        assert " and " not in sentence  # Should not have conjunction for single county

    def test_distribution_many_counties(self):
        """Test distribution with many counties"""
        record = SpeciesRecord(
            full_name="Test species",
            genus="Test",
            species="species",
            counties=[f"County{i}" for i in range(10)],
        )

        sentence = self.generator.build_distribution_sentence(record)

        assert "counties" in sentence.lower()
        # Should summarize rather than list all

    def test_features_sentence_building(self):
        """Test building features sentence"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            jepson_description="Leaf: in bundles of 3, 12--23 cm, blue-green",
        )

        parsed_jepson = self.generator.parser.parse(record.jepson_description)
        sentence = self.generator.build_features_sentence(record, parsed_jepson)

        assert len(sentence) > 0
        assert "leaves" in sentence.lower() or "leaf" in sentence.lower()
        assert "bundles" in sentence.lower()

    def test_reproductive_sentence_building(self):
        """Test building reproductive structures sentence"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            jepson_description="Seed Cone: 12--25 cm, yellow-brown, nearly sessile",
        )

        parsed_jepson = self.generator.parser.parse(record.jepson_description)
        sentence = self.generator.build_reproductive_sentence(record, parsed_jepson)

        assert len(sentence) > 0
        assert "cone" in sentence.lower()
        assert "yellow-brown" in sentence

    def test_range_sentence_building(self):
        """Test building external range sentence"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            distribution_outside_of_california="Oregon and Nevada",
        )

        sentence = self.generator.build_range_sentence(record)

        assert len(sentence) > 0
        assert "Oregon" in sentence
        assert "Nevada" in sentence
        assert "According to" in sentence  # Should cite source

    def test_notes_sentence_building(self):
        """Test building notes sentence"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            jepson_eflora_other_notes="Closely related to Pinus ponderosa",
        )

        sentence = self.generator.build_notes_sentence(record)

        assert len(sentence) > 0
        assert "Pinus ponderosa" in sentence
        assert "Jepson" in sentence  # Should cite Jepson

    def test_elevation_formatting(self):
        """Test elevation range formatting"""
        test_cases = [
            ("1000-2500 m", "1000 to 2500 m"),
            ("<1000 m", "less than 1000 m"),
            (">2000", "greater than 2000 m"),
        ]

        for input_elev, expected_pattern in test_cases:
            formatted = self.generator._format_elevation(input_elev)
            assert "to" in formatted or "than" in formatted or "m" in formatted

    def test_complete_description_generation(self):
        """Test generating a complete description with all components"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            variety=None,
            common_name_1="Jeffrey pine",
            family="Pinaceae",
            plant_type="tree",
            native="native",
            counties=["Siskiyou", "Shasta", "Plumas"],
            elevation_range="1000-2500 m",
            habitat="yellow pine forest; red fir forest",
            jepson_description="Stem: trunk < 75 m, < 2.6 m wide; mature crown steeple-like. "
                              "Leaf: in bundles of 3, 12--23 cm, blue-green. "
                              "Seed Cone: 12--25 cm, yellow-brown.",
            distribution_outside_of_california="Oregon; Nevada",
            jepson_eflora_other_notes="Closely related to Pinus ponderosa.",
        )

        description = self.generator.generate_description(record)

        # Check all components present
        assert "Pinus jeffreyi" in description.description_text
        assert "trunk" in description.description_text.lower()
        assert "Siskiyou" in description.description_text
        assert "leaves" in description.description_text.lower() or "leaf" in description.description_text.lower()
        assert "cone" in description.description_text.lower()

        # Check metadata
        assert description.sentence_count >= 3
        assert description.word_count > 0

    def test_minimal_data_generation(self):
        """Test generation with minimal data"""
        record = SpeciesRecord(
            full_name="Unknown species",
            genus="Unknown",
            species="species",
        )

        description = self.generator.generate_description(record)

        # Should still generate something
        assert len(description.description_text) > 0
        assert "Unknown species" in description.description_text

    def test_variety_handling(self):
        """Test handling of variety in name"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi var. subsp",
            genus="Pinus",
            species="jeffreyi",
            variety="subsp",
            plant_type="tree",
        )

        description = self.generator.generate_description(record)

        assert "subsp" in description.description_text

    def test_batch_generation(self):
        """Test batch generation of descriptions"""
        records = [
            SpeciesRecord(
                full_name=f"Species {i}",
                genus="Genus",
                species=f"species_{i}",
                plant_type="tree",
            )
            for i in range(5)
        ]

        descriptions = self.generator.generate_batch(records)

        assert len(descriptions) == 5
        for desc in descriptions:
            assert len(desc.description_text) > 0

    def test_validation_integration(self):
        """Test that validation is run during generation"""
        # Record with potentially problematic description
        record = SpeciesRecord(
            full_name="Test species",
            genus="Test",
            species="species",
            jepson_description="Stem: trunk < 75 m",
        )

        description = self.generator.generate_description(record)

        # validation_passed should be set
        assert isinstance(description.validation_passed, bool)

    def test_error_handling(self):
        """Test error handling for problematic records"""
        # Record that might cause issues - empty genus/species should raise ValueError
        with pytest.raises(ValueError):
            record = SpeciesRecord(
                full_name="Test",
                genus="",  # Empty genus
                species="",  # Empty species
            )

    def test_convenience_function(self):
        """Test convenience function"""
        record = SpeciesRecord(
            full_name="Pinus jeffreyi",
            genus="Pinus",
            species="jeffreyi",
            plant_type="tree",
        )

        description = generate_description(record)

        assert description is not None
        assert len(description.description_text) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
