# Quick Start Guide

## Installation

```bash
# Navigate to project directory
cd species-description-generator

# Install dependencies
pip install -r requirements.txt
```

## Basic Usage

### 1. Generate Descriptions

```bash
# Generate all descriptions from CSV
python scripts/generate_all.py input.csv output.md

# With progress tracking and batch size
python scripts/generate_all.py input.csv output.md --batch-size 100

# Generate with validation only (no output)
python scripts/generate_all.py input.csv --validate-only --summary validation_summary.md
```

### 2. Validate Existing Descriptions

```bash
# Validate descriptions and generate report
python scripts/validate_batch.py output.md --report validation_report.md

# Show errors only
python scripts/validate_batch.py output.md --errors-only
```

### 3. Quality Control Review

```bash
# Generate random sample for human review
python scripts/spot_check.py output.md --sample-size 100 --output review.md

# Include source data for comparison
python scripts/spot_check.py output.md --source input.csv --sample-size 50
```

## Example Workflow

```bash
# Step 1: Test with sample data
python scripts/generate_all.py examples/sample_input_simple.csv test_output.md

# Step 2: Review test output
cat test_output.md

# Step 3: Validate test output
python scripts/validate_batch.py test_output.md --report test_validation.md

# Step 4: Spot check a sample
python scripts/spot_check.py test_output.md --source examples/sample_input_simple.csv --sample-size 5

# Step 5: If tests pass, run on full dataset
python scripts/generate_all.py full_data.csv descriptions.md --batch-size 500
```

## Advanced Usage

### Resume from Checkpoint

If generation is interrupted, resume from where it stopped:

```bash
python scripts/generate_all.py input.csv output.md --resume
```

### Process Specific Range

Process only a subset of records:

```bash
python scripts/generate_all.py input.csv output.md --start 0 --end 1000
```

### Generate by Family or Genus

Create separate files for each family or genus:

```bash
# By family
python scripts/generate_all.py input.csv --output-dir output_by_family/ --by-family

# By genus
python scripts/generate_all.py input.csv --output-dir output_by_genus/ --by-genus
```

### Generate Summary Statistics

```bash
python scripts/generate_all.py input.csv output.md --summary stats.md
```

## Expected Input Format

Your CSV file should have these columns:

- `full_name` - Complete scientific name
- `genus` - Genus name
- `species` - Species epithet
- `variety` - Variety/subspecies (optional)
- `common_name_1`, `common_name_2` - Common names
- `family` - Family name
- `plant_type` - Type (tree, shrub, herb, etc.)
- `native` - Native/introduced status
- `counties_1` through `counties_58` - California counties
- `elevation_range` - Elevation range
- `habitat` - Habitat description
- `jepson_description` - Jepson eFlora description (primary source)
- `jepson_eflora_other_notes` - Additional notes
- `synonyms_1` through `synonyms_20` - Synonyms
- `flowering_time` - Flowering period
- Conservation status fields (optional)

## Expected Output Format

Generated descriptions follow this markdown format:

```markdown
### Genus species (Common Name)
**Family:** Family Name | **Status:** Status Code | **Type:** Plant Type

Description text with 3-6 sentences covering physical characteristics,
distribution, features, and reproductive structures. All information
sourced from Jepson eFlora and other data fields.

**Synonyms:** Synonym1, Synonym2
**Flowering:** Month-Month
**Validation:** ✓

---
```

## Validation Rules

The tool enforces strict accuracy rules:

- **No subjective language**: No adjectives like "beautiful", "impressive", "remarkable"
- **No superlatives**: No phrases like "one of California's", "most common"
- **Proper measurements**: All measurements must include units and operators
- **Technical terms**: Must come from Jepson descriptions
- **Citations required**: External sources must be cited explicitly

## Troubleshooting

### CSV Parsing Errors

If you see "Error tokenizing data" errors:
- Ensure fields with commas are quoted properly
- Check for stray commas in description fields
- Try simplifying Jepson descriptions for testing

### Validation Failures

If many descriptions fail validation:
- Check validation report for specific issues
- Review config.yaml for prohibited terms
- Ensure Jepson descriptions are properly formatted

### Memory Issues

For very large datasets (10,000+ records):
- Reduce batch size: `--batch-size 50`
- Process in chunks using `--start` and `--end`
- Generate by family/genus instead of single file

## Configuration

Edit `config.yaml` to customize:

- Prohibited words and phrases
- Technical terms whitelist
- Measurement validation patterns
- Output formatting rules
- Processing settings

## Testing

Run the test suite:

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_generator.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## Getting Help

For command-specific help:

```bash
python scripts/generate_all.py --help
python scripts/validate_batch.py --help
python scripts/spot_check.py --help
```

## Success Criteria

Your descriptions are ready when:

1. ✓ All descriptions pass validation (100% pass rate)
2. ✓ Spot check reviews show accurate, factual content
3. ✓ No prohibited language detected
4. ✓ All technical terms sourced from Jepson
5. ✓ Proper citations for external information
6. ✓ Consistent format across all descriptions

## Next Steps

Once descriptions are generated and validated:

1. Review spot check samples
2. Address any validation failures
3. Run full validation on entire dataset
4. Generate summary statistics
5. Export to desired format

For production use with 13,000+ species:
- Use checkpoints for resume capability
- Process in batches of 500-1000
- Generate separate validation reports
- Conduct thorough spot checking (sample size 200+)
