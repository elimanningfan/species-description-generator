# Educational Mode

## Overview

The Species Description Generator now supports two generation modes:

1. **Technical Mode** (default): Generates factual, objective descriptions for environmental consulting
2. **Educational Mode** (new): Generates plain-language, field-guide style descriptions for general audiences

## Usage

### Generate Technical Descriptions
```bash
python scripts/generate_all.py input.csv output.md
```

### Generate Educational Descriptions
```bash
python scripts/generate_all.py input.csv output.md --educational
```

## Comparison

### Technical Mode
**Target Audience:** Environmental consultants, biologists, technical reports

**Style:**
- Preserves technical botanical terms from Jepson eFlora
- Strict factual format following template
- Uses measurement operators (< 75 m, 3--9 cm)
- Citations for external sources
- 3-6 sentences

**Example:**
> Pinus jeffreyi has trunk less than 75 m and less than 2.6 m wide; mature crown steeple-like.. This species occurs in Siskiyou, Shasta, and Plumas at elevations 1000 to 2500 m in yellow pine forest; red fir forest. The leaves are in bundles of 3 measuring 12 to 23 cm blue-green. Seed. The cones are 12 to 25 cm yellow-brown nearly sessile.. According to distribution data, the species' range extends Oregon; Nevada. According to Jepson eFlora, Closely related to Pinus ponderosa.

### Educational Mode
**Target Audience:** General public, nature enthusiasts, students, educators

**Style:**
- Translates technical terms to plain language
- Flowing narrative appropriate for field guides
- Readable measurements ("up to 75 meters tall")
- Natural language structure
- 3-5 sentences

**Example:**
> The Jeffrey pine is a tree native to California. It features trunk up to 75 meters tall and up to 2.6 meters wide with a pointed, cone-shaped crown. This species thrives at elevations of 1,000 to 2,500 meters in yellow pine forest and red fir forest found in Siskiyou, Shasta, and Plumas. Its cones are distinctive, with yellow-brown cones 12 to 25 centimeters long, nearly without a stalk. Closely related to Pinus ponderosa.

## Technical Translation

Educational mode automatically translates technical botanical terms:

| Technical Term | Plain Language |
|---------------|----------------|
| glabrous | smooth |
| pubescent | hairy |
| tomentose | woolly |
| steeple-like | pointed, cone-shaped |
| adaxially | on the upper surface |
| abaxially | on the lower surface |
| exserted | extending beyond |
| included | contained within |
| lanceolate | lance-shaped |
| ovate | egg-shaped |
| cordate | heart-shaped |
| sessile | without a stalk |
| pendulous | hanging downward |
| < 75 m | up to 75 meters |
| 3--9 cm | 3 to 9 centimeters |
| +- scaly | somewhat scaly |

## Educational Mode Features

### Description Structure

1. **Sentence 1: Introduction**
   - Common name and plant type
   - Native status
   - Primary habitat

2. **Sentence 2: Physical Description**
   - Observable features (bark, crown, leaves)
   - Key visual characteristics
   - Measurements in readable format

3. **Sentence 3: Habitat & Location**
   - Elevation range
   - Habitat types
   - Distribution (for limited ranges)

4. **Sentence 4-5: Additional Context** (optional)
   - Distinguishing features (cones, flowers)
   - Conservation status
   - Ecological notes

### Validation

Both modes use the same validation rules:
- No superlatives or subjectives not in source data
- Proper measurement formatting
- Appropriate sentence count
- Factual accuracy

Educational mode has slightly different validation:
- Allows "up to" for measurements
- Expects 3-5 sentences (vs 3-6 for technical)
- More flexible on technical term usage

## Implementation

The educational mode is implemented in `src/educational_generator.py`:

- **TechnicalTranslator**: Converts botanical jargon to plain language
- **EducationalGenerator**: Generates field-guide style descriptions
- Integration with main CLI via `--educational` flag

## Side-by-Side Testing

To compare both modes on the same data:

```bash
# Generate technical descriptions
python scripts/generate_all.py input.csv technical_output.md

# Generate educational descriptions
python scripts/generate_all.py input.csv educational_output.md --educational

# Compare the outputs
diff technical_output.md educational_output.md
```

## Quality Control

Both modes support the same QC tools:

```bash
# Validate batch
python scripts/validate_batch.py output.md

# Spot check
python scripts/spot_check.py output.md 10
```

## Guidelines

### When to Use Technical Mode
- Environmental impact reports
- Scientific publications
- Regulatory documentation
- Technical consulting work
- Professional correspondence

### When to Use Educational Mode
- Field guides
- Educational materials
- Public outreach documents
- Nature center displays
- General audience publications
- Interpretive signage

## Future Enhancements

Potential improvements for educational mode:
- Add pronunciation guides for scientific names
- Include seasonal information more prominently
- Add "Look for" sections with identification tips
- Include range maps or distribution information
- Add "Similar species" comparisons
