"""Tests for Jepson description parser"""

import pytest
from src.parser import JepsonParser, parse_jepson_description


class TestJepsonParser:
    """Test suite for JepsonParser class"""

    def setup_method(self):
        """Set up test fixtures"""
        self.parser = JepsonParser()

    def test_basic_parsing(self):
        """Test basic parsing of a simple description"""
        description = "Stem: trunk < 75 m, < 2.6 m wide; mature crown steeple-like"
        result = self.parser.parse(description)

        assert 'stem' in result
        assert 'raw_text' in result['stem']
        assert 'trunk' in result['stem']['raw_text']

    def test_measurement_extraction(self):
        """Test extraction of measurements with units"""
        description = "Stem: trunk < 75 m, < 2.6 m wide"
        result = self.parser.parse(description)

        measurements = result['stem']['measurements']
        assert len(measurements) >= 2

        # Check first measurement
        assert any('75' in m['raw'] for m in measurements)
        assert any('m' == m['unit'] for m in measurements)

    def test_measurement_formatting_less_than(self):
        """Test formatting of less than operator"""
        value = self.parser._format_measurement('< 75')
        assert value == 'less than 75'

    def test_measurement_formatting_greater_than(self):
        """Test formatting of greater than operator"""
        value = self.parser._format_measurement('> 10')
        assert value == 'greater than 10'

    def test_measurement_formatting_range(self):
        """Test formatting of ranges"""
        value = self.parser._format_measurement('1--2.5')
        assert value == '1 to 2.5'

        value = self.parser._format_measurement('1—2.5')
        assert value == '1 to 2.5'

    def test_measurement_formatting_approximate(self):
        """Test formatting of approximate operator"""
        value = self.parser._format_measurement('± 5')
        assert value == 'approximately 5'

        value = self.parser._format_measurement('~ 5')
        assert value == 'approximately 5'

    def test_multiple_sections(self):
        """Test parsing description with multiple sections"""
        description = """
        Stem: trunk < 75 m; bark scaly.
        Leaf: linear, 15--25 mm.
        Seed Cone: pendulous, 5--10 cm.
        """
        result = self.parser.parse(description)

        assert 'stem' in result
        assert 'leaf' in result
        assert 'seed_cone' in result

    def test_characteristics_extraction(self):
        """Test extraction of characteristic phrases"""
        description = "Stem: trunk < 75 m; bark scaly; crown steeple-like"
        result = self.parser.parse(description)

        characteristics = result['stem']['characteristics']
        assert len(characteristics) >= 3
        assert any('scaly' in char.lower() for char in characteristics)

    def test_technical_terms_extraction(self):
        """Test extraction of technical botanical terms"""
        description = "Leaf: linear, glabrous, acute; Stem: tomentose, exserted"
        result = self.parser.parse(description)

        terms = self.parser.get_technical_terms(result)
        assert 'linear' in terms
        assert 'glabrous' in terms
        assert 'acute' in terms
        assert 'tomentose' in terms

    def test_empty_description(self):
        """Test handling of empty description"""
        result = self.parser.parse("")
        assert result == {}

        result = self.parser.parse(None)
        assert result == {}

    def test_malformed_description(self):
        """Test handling of malformed input"""
        # Description without clear sections
        description = "Some random text without structure"
        result = self.parser.parse(description)

        # Should still parse into 'general' section
        assert len(result) > 0

    def test_extract_stem_description(self):
        """Test building natural language stem description"""
        description = "Stem: trunk < 75 m, < 2.6 m wide; mature crown steeple-like"
        parsed = self.parser.parse(description)

        stem_desc = self.parser.extract_stem_description(parsed)
        assert len(stem_desc) > 0
        assert 'trunk' in stem_desc.lower() or 'crown' in stem_desc.lower()

    def test_extract_leaf_description(self):
        """Test building natural language leaf description"""
        description = "Leaf: linear, 15--25 mm, glabrous"
        parsed = self.parser.parse(description)

        leaf_desc = self.parser.extract_leaf_description(parsed)
        assert len(leaf_desc) > 0
        assert 'linear' in leaf_desc.lower()

    def test_extract_reproductive_structures(self):
        """Test extraction of reproductive structure descriptions"""
        description = "Seed Cone: pendulous, 5--10 cm, brown. Pollen Cone: yellow, 3--5 mm"
        parsed = self.parser.parse(description)

        repro_desc = self.parser.extract_reproductive_structures(parsed)
        assert len(repro_desc) > 0
        assert 'pendulous' in repro_desc.lower() or 'cone' in repro_desc.lower()

    def test_complex_real_world_example(self):
        """Test with a complex real-world style description"""
        description = """
        Stem: trunk < 75 m, < 2.6 m wide; bark red-brown, furrowed;
        mature crown steeple-like; young crown conic.
        Leaf: simple, scale-like, 3--6 mm, in whorls of 3, glandular,
        aromatic when crushed.
        Seed Cone: berry-like, 5--9 mm wide, glaucous, maturing in 2 years;
        seeds 1--3.
        """
        result = self.parser.parse(description)

        # Should have all three sections
        assert 'stem' in result
        assert 'leaf' in result
        assert 'seed_cone' in result

        # Should extract multiple measurements
        stem_measurements = result['stem']['measurements']
        assert len(stem_measurements) >= 2

        leaf_measurements = result['leaf']['measurements']
        assert len(leaf_measurements) >= 1

    def test_convenience_function(self):
        """Test convenience function"""
        description = "Stem: trunk < 75 m"
        result = parse_jepson_description(description)

        assert 'stem' in result
        assert result['stem']['raw_text'] == 'trunk < 75 m'


class TestEdgeCases:
    """Test edge cases and error handling"""

    def setup_method(self):
        """Set up test fixtures"""
        self.parser = JepsonParser()

    def test_unicode_characters(self):
        """Test handling of unicode characters"""
        description = "Leaf: 5—10 mm, ± hairy"
        result = self.parser.parse(description)
        assert 'leaf' in result

    def test_mixed_case_sections(self):
        """Test sections with various capitalizations"""
        description = "STEM: tall. Leaf: wide. seed cone: small"
        result = self.parser.parse(description)

        # Should normalize to lowercase with underscores
        assert any(key.startswith('stem') for key in result.keys())

    def test_very_long_description(self):
        """Test handling of very long descriptions"""
        description = "Stem: " + "trunk < 75 m; " * 50
        result = self.parser.parse(description)

        assert 'stem' in result
        # Should not crash or hang

    def test_measurements_without_spaces(self):
        """Test measurements without spaces"""
        description = "Leaf: 15--25mm, <30cm"
        result = self.parser.parse(description)

        measurements = result['leaf']['measurements']
        # Should still extract measurements
        assert len(measurements) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
