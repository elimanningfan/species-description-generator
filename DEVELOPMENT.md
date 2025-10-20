# Development Guide

This guide is for contributors who want to extend or modify the Species Description Generator.

## Development Setup

### Prerequisites

- Python 3.9+
- pip
- git

### Initial Setup

```bash
# Clone repository
git clone <repository-url>
cd species-description-generator

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov mypy black flake8
```

## Project Architecture

### Core Modules

```
src/
├── __init__.py        # Data structures (SpeciesRecord, SpeciesDescription, ValidationResult)
├── parser.py          # Jepson description parser
├── validator.py       # Description validator
├── generator.py       # Description generator
├── database.py        # CSV data loader
└── formatter.py       # Output formatter
```

###  Data Flow

```
CSV File → Database (load) → SpeciesRecord[]
         ↓
SpeciesRecord → Generator → SpeciesDescription
         ↓
SpeciesDescription → Validator → ValidationResult
         ↓
SpeciesDescription[] → Formatter → Markdown Output
```

### Key Classes

#### `SpeciesRecord` (src/__init__.py)
Input data model with all fields from SpeciesListPro database.

**Key fields:**
- Taxonomic: genus, species, variety, family
- Distribution: counties[], elevation_range, habitat
- Descriptions: jepson_description, jepson_eflora_other_notes
- Status: california_rare_plant_rank, federal/state listing status

#### `SpeciesDescription` (src/__init__.py)
Output data model with generated description and metadata.

**Key fields:**
- `record`: Source SpeciesRecord
- `description_text`: Generated description
- `validation_passed`: Validation status
- `parsed_jepson`: Parsed Jepson data used

#### `JepsonParser` (src/parser.py)
Parses structured Jepson botanical descriptions.

**Key methods:**
- `parse()`: Parse description into sections
- `_extract_measurements()`: Extract measurements with units
- `_format_measurement()`: Expand abbreviations, convert ranges
- `get_technical_terms()`: Extract botanical terms

#### `DescriptionValidator` (src/validator.py)
Validates descriptions against accuracy rules.

**Key methods:**
- `validate_description()`: Main validation entry point
- `check_prohibited_language()`: Find prohibited words
- `verify_measurements()`: Check measurement formatting
- `check_adjectives()`: Find unsupported adjectives

#### `DescriptionGenerator` (src/generator.py)
Generates descriptions from templates and source data.

**Key methods:**
- `generate_description()`: Main generation entry point
- `build_physical_sentence()`: Physical description
- `build_distribution_sentence()`: Distribution info
- `build_features_sentence()`: Leaf/feature description
- `build_reproductive_sentence()`: Cone/flower description

#### `SpeciesDatabase` (src/database.py)
Loads and processes CSV data.

**Key methods:**
- `load_species_data()`: Load CSV file
- `merge_county_columns()`: Merge counties_1..58
- `merge_synonym_columns()`: Merge synonyms_1..20
- `iter_batches()`: Iterate over data in batches

#### `DescriptionFormatter` (src/formatter.py)
Formats descriptions as markdown.

**Key methods:**
- `format_description()`: Format single description
- `create_header()`: Generate header with badges
- `compile_batch()`: Write batch to file
- `compile_by_family()`: Group by family
- `generate_summary_statistics()`: Generate stats

## Development Workflow

### Adding New Features

1. **Write tests first** (TDD approach)
   ```bash
   # Create test file
   touch tests/test_new_feature.py

   # Write failing tests
   # Implement feature
   # Run tests until they pass
   ```

2. **Update documentation**
   - Add docstrings to new functions
   - Update README.md if user-facing
   - Add examples to relevant docs

3. **Run validation**
   ```bash
   # Run tests
   pytest tests/ -v

   # Check code style
   flake8 src/ scripts/ tests/

   # Format code
   black src/ scripts/ tests/

   # Type checking
   mypy src/
   ```

### Testing

#### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_parser.py -v

# Specific test
pytest tests/test_parser.py::TestJepsonParser::test_basic_parsing -v

# With coverage
pytest --cov=src --cov-report=html

# Integration tests only
pytest -m integration

# Skip slow tests
pytest -m "not slow"
```

#### Writing Tests

**Test structure:**
```python
import pytest
from src.module import Function

class TestFeature:
    """Test suite for Feature"""

    def setup_method(self):
        """Setup for each test"""
        self.fixture = create_fixture()

    def test_basic_functionality(self):
        """Test basic case"""
        result = Function(self.fixture)
        assert result == expected

    def test_edge_case(self):
        """Test edge case"""
        # ...

class TestEdgeCases:
    """Test edge cases and error handling"""
    # ...
```

**Test markers:**
```python
@pytest.mark.unit  # Unit test
@pytest.mark.integration  # Integration test
@pytest.mark.slow  # Slow-running test
```

### Code Style

**Follow PEP 8 with these specifics:**
- Line length: 100 characters (not 80)
- Indentation: 4 spaces
- Docstrings: Google style
- Type hints: Use throughout

**Example:**
```python
def function_name(param1: str, param2: int = 0) -> Dict[str, Any]:
    """
    Brief description.

    Longer description if needed.

    Args:
        param1: Description of param1
        param2: Description of param2 (default: 0)

    Returns:
        Dictionary with results

    Raises:
        ValueError: If param1 is invalid
    """
    pass
```

### Configuration

#### config.yaml Structure

```yaml
prohibited_words: [...]      # Words never allowed
prohibited_phrases: [...]    # Phrases never allowed
jepson_technical_terms: [...] # Allowed botanical terms
measurement_patterns: {...}  # Regex for measurements
output: {...}                # Output settings
column_mappings: {...}       # CSV column mappings
processing: {...}            # Processing settings
logging: {...}               # Logging config
```

To add new validation rules:
1. Add to `config.yaml`
2. Update `DescriptionValidator` to check the rule
3. Add test cases for the new rule
4. Update `RULES.md` documentation

### Logging

Use Python's logging module:

```python
import logging

logger = logging.getLogger(__name__)

# Log levels
logger.debug("Detailed information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred")
logger.exception("Error with stack trace")
```

### Error Handling

**Graceful degradation:**
```python
try:
    # Attempt operation
    result = risky_operation()
except SpecificError as e:
    logger.error(f"Specific error: {e}")
    # Return fallback or minimal result
    return fallback_value
except Exception as e:
    logger.exception(f"Unexpected error: {e}")
    # Don't crash - return something
    return minimal_safe_value
```

## Extending the Tool

### Adding New Description Components

To add a new sentence type:

1. **Update Generator** (src/generator.py)
   ```python
   def build_new_sentence(self, record: SpeciesRecord,
                         parsed_jepson: Dict[str, Any]) -> str:
       """Build new sentence from data"""
       # Implementation
       pass
   ```

2. **Update generation flow**
   ```python
   def generate_description(self, record: SpeciesRecord):
       # ... existing sentences ...
       new_sentence = self.build_new_sentence(record, parsed_jepson)
       if new_sentence:
           sentences.append(new_sentence)
   ```

3. **Add tests**
   ```python
   def test_new_sentence_building(self):
       """Test building new sentence"""
       # Test implementation
   ```

### Adding New Validation Rules

1. **Add to config.yaml**
   ```yaml
   new_rule:
     pattern: "regex pattern"
     message: "Error message"
   ```

2. **Implement validation** (src/validator.py)
   ```python
   def _check_new_rule(self, text: str, result: ValidationResult):
       """Check new validation rule"""
       if violation_found:
           result.add_issue(
               ValidationSeverity.ERROR,
               "Rule violated",
               suggestion="How to fix"
           )
   ```

3. **Add to validation chain**
   ```python
   def validate_description(self, description: str, ...):
       # ... existing checks ...
       self._check_new_rule(description, result)
   ```

### Adding New Output Formats

1. **Extend Formatter** (src/formatter.py)
   ```python
   def format_as_json(self, description: SpeciesDescription) -> str:
       """Format description as JSON"""
       import json
       return json.dumps({
           'species': description.record.full_name,
           'description': description.description_text,
           # ... more fields ...
       })
   ```

2. **Add CLI option** (scripts/generate_all.py)
   ```python
   parser.add_argument('--format',
                      choices=['markdown', 'json', 'html'],
                      default='markdown')
   ```

## Performance Optimization

### Profiling

```bash
# Profile script
python -m cProfile -s cumulative scripts/generate_all.py input.csv output.md

# Line profiling
pip install line_profiler
kernprof -l -v scripts/generate_all.py
```

### Memory Management

For large datasets (10,000+ records):

- Use batch processing with `iter_batches()`
- Write output incrementally (append mode)
- Don't load entire dataset into memory
- Use generators where possible

### Optimization Tips

1. **Parser**: Compile regex patterns once in `__init__`
2. **Validator**: Cache config loading
3. **Generator**: Reuse parser/validator instances
4. **Database**: Use pandas chunking for huge CSVs

## Debugging

### Debug Mode

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Or in script
python scripts/generate_all.py input.csv output.md --verbose
```

### Common Issues

**Issue**: CSV parsing errors
**Solution**: Check for unquoted commas in fields, ensure UTF-8 encoding

**Issue**: Memory errors with large datasets
**Solution**: Reduce batch size, process in chunks

**Issue**: Validation failures
**Solution**: Check `config.yaml` rules, review validation report

## Contributing

### Pull Request Process

1. Create feature branch
   ```bash
   git checkout -b feature/my-new-feature
   ```

2. Make changes with tests
   ```bash
   # Make changes
   # Write tests
   pytest tests/
   ```

3. Update documentation
   ```bash
   # Update relevant .md files
   # Update docstrings
   ```

4. Format and lint
   ```bash
   black src/ scripts/ tests/
   flake8 src/ scripts/ tests/
   mypy src/
   ```

5. Commit and push
   ```bash
   git add .
   git commit -m "Add new feature"
   git push origin feature/my-new-feature
   ```

6. Create pull request
   - Describe changes
   - Link to any issues
   - Include test results

### Code Review Checklist

- [ ] Tests pass (96%+ pass rate acceptable)
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] No performance regressions
- [ ] Error handling implemented
- [ ] Logging added where appropriate
- [ ] Type hints included
- [ ] Docstrings complete

## Release Process

1. Update version number
2. Run full test suite
3. Update CHANGELOG.md
4. Create git tag
5. Build distribution
6. Deploy/release

## Getting Help

- Check existing tests for examples
- Review docstrings in source code
- Read RULES.md for validation logic
- See QUICKSTART.md for usage examples

## Resources

- [Jepson eFlora](https://ucjeps.berkeley.edu/eflora/)
- [SpeciesListPro Schema Documentation](https://...)
- [PEP 8 Style Guide](https://pep8.org/)
- [pytest Documentation](https://docs.pytest.org/)
