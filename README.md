# Species Description Generator

A standalone Python tool that generates accurate, factual species descriptions from SpeciesListPro database records. Supports both **technical** (consulting) and **educational** (field-guide) description styles.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![No External Services](https://img.shields.io/badge/external%20services-none-green.svg)]()

## Overview

This tool processes species records and generates consistent, validated descriptions that:
- ✅ Use only facts from source data (no AI/ML)
- ✅ Support dual modes: technical and educational
- ✅ Contain no subjective language or unsupported adjectives
- ✅ Follow identical structural patterns
- ✅ Include built-in validation to catch errors
- ✅ Scale efficiently for large datasets (13,000+ records)
- ✅ Run completely offline with no external dependencies

## Key Features

- **Dual Generation Modes**:
  - Technical mode for environmental consulting
  - Educational mode for field guides and general audiences
- **Accuracy-First Design**: Descriptions use only information from source data
- **Strict Validation**: Multiple validation layers catch prohibited language
- **Consistent Output**: All descriptions follow identical templates
- **Batch Processing**: Handle large datasets with checkpoint/resume capability
- **Quality Control Tools**: Built-in spot checking and validation reporting
- **Standalone**: No AI services, API keys, or external dependencies required

## Requirements

- **Python 3.9 or higher**
- Standard Python packages (pandas, pyyaml, click, tqdm)
- **No Claude Code, AI tools, or external services needed**
- Works completely offline

## Installation

See **[INSTALL.md](INSTALL.md)** for detailed setup instructions.

Quick install:
```bash
# Clone the repository
git clone <repository-url>
cd species-description-generator

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Start

```bash
# Generate technical descriptions (default)
python scripts/generate_all.py input.csv output.md

# Generate educational (field-guide) descriptions
python scripts/generate_all.py input.csv output.md --educational

# Generate with progress tracking
python scripts/generate_all.py input.csv output.md --batch-size 100

# Validate only (no output)
python scripts/generate_all.py input.csv --validate-only

# Resume from checkpoint
python scripts/generate_all.py input.csv output.md --resume
```

See **[QUICKSTART.md](QUICKSTART.md)** for more examples and **[EDUCATIONAL_MODE.md](EDUCATIONAL_MODE.md)** for details on the educational mode.

## Project Structure

```
species-description-generator/
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── config.yaml           # Validation rules and settings
├── src/
│   ├── __init__.py
│   ├── parser.py         # Parse Jepson descriptions
│   ├── validator.py      # Validate against rules
│   ├── generator.py      # Generate descriptions
│   ├── database.py       # Handle input data
│   └── formatter.py      # Format output
├── templates/
│   ├── description_template.txt
│   └── rules.yaml
├── tests/
│   ├── test_parser.py
│   ├── test_validator.py
│   └── test_generator.py
├── examples/
│   ├── sample_input.csv
│   └── expected_output.md
└── scripts/
    ├── generate_all.py
    ├── validate_batch.py
    └── spot_check.py
```

## Usage

### Basic Generation

```bash
python scripts/generate_all.py data/species_list.csv output/descriptions.md
```

### Batch Processing

```bash
# Process in batches of 50
python scripts/generate_all.py input.csv output.md --batch-size 50

# Process specific range
python scripts/generate_all.py input.csv output.md --start 0 --end 1000
```

### Quality Control

```bash
# Validate a batch of descriptions
python scripts/validate_batch.py output.md --report validation_report.txt

# Generate random sample for human review
python scripts/spot_check.py output.md --sample-size 100 --output review.md
```

## Input Data Format

Expected CSV columns from SpeciesListPro:
- `full_name`, `genus`, `species`, `variety`
- `common_name_1`, `common_name_2`
- `family`, `plant_type`, `native`
- `california_rare_plant_rank`, `global_rank`, `state_rank`
- `federal_listing_status`, `state_listing_status`
- `counties_1` through `counties_58`
- `elevation_range`, `habitat`
- `distribution_outside_of_california`
- `bioregional_distributions`
- `jepson_description`, `jepson_eflora_other_notes`
- `synonyms_1` through `synonyms_20`
- `usace_wetland_status`, `monocot_dicot`
- `flowering_time`, `ipc_listed_weed`

## Output Format

Generated descriptions follow this markdown format:

```markdown
### Genus species (Common Name)
**Family:** Family Name | **Status:** Status Code | **Type:** Plant Type

Description text here with 3-6 sentences covering physical description,
distribution, key features, and reproductive structures.

---
```

## Validation Rules

The tool enforces strict accuracy rules:
- No subjective adjectives or superlatives
- All measurements must include units and operators
- Technical terms must come from Jepson descriptions
- Conservation status codes not interpreted
- No external knowledge without citations

See `config.yaml` for complete rule definitions.

## Configuration

Edit `config.yaml` to customize:
- Prohibited words and phrases
- Technical terms whitelist
- Column mappings
- Output settings

## Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## Troubleshooting

### Import errors
Ensure all dependencies are installed: `pip install -r requirements.txt`

### Memory issues with large datasets
Reduce batch size: `--batch-size 50`

### Validation failures
Check `config.yaml` rules and review validation report

### Malformed input data
Use `--validate-only` to identify problematic records

## Contributing

See `DEVELOPMENT.md` for contributor guidelines and `RULES.md` for complete accuracy rule reference.

## Documentation

- **[INSTALL.md](INSTALL.md)** - Detailed installation instructions
- **[QUICKSTART.md](QUICKSTART.md)** - Usage examples and tutorials
- **[EDUCATIONAL_MODE.md](EDUCATIONAL_MODE.md)** - Technical vs Educational modes
- **[RULES.md](RULES.md)** - Complete accuracy rules reference
- **[DEVELOPMENT.md](DEVELOPMENT.md)** - Contributor guide and architecture

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- Data source: Jepson eFlora (UC Berkeley Jepson Herbarium)
- Inspired by plant-description-writer skill approach for educational mode
