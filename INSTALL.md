# Installation Guide

## Requirements

- **Python 3.9 or higher**
- No external services required (runs completely offline)
- No Claude Code or AI tools needed

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd species-description-generator
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
# Run test suite
pytest

# Test on sample data
python scripts/generate_all.py examples/sample_input_simple.csv test_output.md
```

You should see output like:
```
INFO - Loaded 4 records
INFO - Generating descriptions...
Generating: 100%|██████████| 4/4 [00:00<00:00, 1234.56it/s]
INFO - GENERATION COMPLETE
INFO - Validation passed: 4 (100.0%)
```

## Usage

### Generate Technical Descriptions (Default)
```bash
python scripts/generate_all.py input.csv output.md
```

### Generate Educational Descriptions
```bash
python scripts/generate_all.py input.csv output.md --educational
```

### Additional Options
```bash
# Process with batch size
python scripts/generate_all.py input.csv output.md --batch-size 100

# Process specific range
python scripts/generate_all.py input.csv output.md --start 0 --end 1000

# Resume from checkpoint
python scripts/generate_all.py input.csv output.md --resume

# Validate only (no output)
python scripts/generate_all.py input.csv --validate-only

# See all options
python scripts/generate_all.py --help
```

## Dependencies Explained

This project uses only standard Python libraries and common data science tools:

- **pandas** (2.0.0+): CSV data handling and manipulation
- **pyyaml** (6.0+): Configuration file parsing
- **click** (8.1.0+): Command-line interface framework
- **tqdm** (4.65.0+): Progress bar display
- **pytest** (7.4.0+): Testing framework
- **pytest-cov** (4.1.0+): Test coverage reporting
- **mypy** (1.5.0+): Optional type checking for development

All dependencies are pure Python packages with no system dependencies.

## Platform Support

This tool works on:
- ✅ macOS
- ✅ Linux
- ✅ Windows
- ✅ Any platform with Python 3.9+

## No External Services Required

This tool:
- ✅ Runs completely offline
- ✅ No API keys needed
- ✅ No internet connection required
- ✅ No cloud services
- ✅ No AI/ML services
- ✅ Deterministic rule-based generation

## Troubleshooting

### Import Errors
If you see `ModuleNotFoundError`, ensure you're in the virtual environment and have installed dependencies:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### CSV Parsing Warnings
Warnings like `Skipping line X: expected Y fields, saw Z` are normal if:
- Your CSV has quoted fields with commas
- Some rows are header/separator rows

The tool will process valid species records and skip invalid rows.

### Test Failures
If tests fail, check:
1. Python version is 3.9+: `python --version`
2. All dependencies installed: `pip list`
3. You're in the project root directory

## Development Setup

For contributors:

```bash
# Install with dev dependencies
pip install -r requirements.txt

# Run tests with coverage
pytest --cov=src --cov-report=html

# Type checking
mypy src/

# Run specific test file
pytest tests/test_generator.py -v
```

## Next Steps

After installation, see:
- **[QUICKSTART.md](QUICKSTART.md)** - Usage examples
- **[README.md](README.md)** - Project overview
- **[RULES.md](RULES.md)** - Accuracy guidelines
- **[EDUCATIONAL_MODE.md](EDUCATIONAL_MODE.md)** - Educational vs technical modes
- **[DEVELOPMENT.md](DEVELOPMENT.md)** - Contributing guide
