# Accuracy Rules Reference

This document defines all validation rules enforced by the Species Description Generator to ensure factual, objective descriptions for environmental consulting use.

## Core Principles

1. **Factual Only**: Use only information from source data
2. **Objective Language**: No subjective adjectives or superlatives
3. **Proper Attribution**: Cite external sources explicitly
4. **Technical Precision**: Measurements with units and operators
5. **Consistent Format**: Identical structure across all descriptions

## Prohibited Language

### Prohibited Words

These words are NEVER allowed in descriptions:

**Aesthetic/Subjective:**
- beautiful, gorgeous, lovely, pretty, handsome, attractive
- stunning, striking, dramatic, spectacular
- magnificent, majestic, impressive, remarkable

**Value Judgments:**
- important, significant, notable, exceptional
- extraordinary, outstanding, superb, excellent
- wonderful, amazing, awesome, incredible

**Intensity (without measurement):**
- very, extremely, highly, remarkably
- exceptionally, incredibly, unusually, particularly

**Status (except in scientific context):**
- rare (except in rank names like "california_rare_plant_rank")
- endangered (except in listing status fields)
- threatened (except in listing status fields)
- critically (except in status codes)

**Size/Comparison (without measurement):**
- huge, massive, enormous, gigantic, tiny
- large, small (use measurements instead)

### Prohibited Phrases

**Superlatives:**
- "one of California's..."
- "among the most..."
- "the most [adjective]"
- "more/less [adjective] than"

**Vague Quantifiers:**
- "up to [number]" → use "less than [number]"
- "down to [number]" → use "greater than [number]"
- "as much as" → use specific range or operator
- "as little as" → use specific range or operator
- "may reach" → use "less than" or range
- "can reach" → use "less than" or range

**Colloquialisms:**
- "can tower over"
- "towers above"
- "quite rare"
- "very [anything]"
- "grows to" → use "less than" or measurements

## Required Patterns

### Measurements

**All measurements MUST include:**
1. A numeric value
2. Proper units (mm, cm, m, km)
3. An operator or range indicator

**Valid formats:**
```
✓ less than 75 m
✓ greater than 10 cm
✓ approximately 5 mm
✓ 12 to 25 cm
✓ 1000 to 2500 m
```

**Invalid formats:**
```
✗ 75 m tall
✗ up to 75 m
✗ about 75 m
✗ 75 meters
✗ very tall
```

### Abbreviation Expansion

**Input → Output:**
- `<` → "less than"
- `>` → "greater than"
- `+-` → "approximately"
- `±` → "approximately"
- `~` → "approximately"
- `--` → " to "
- `—` → " to "

### Technical Terms

**Allowed because from Jepson eFlora:**

**Growth Forms:**
- steeple-like, tree-like, shrub-like
- mat-forming, clump-forming
- rhizomatous, stoloniferous

**Leaf Shapes:**
- linear, lanceolate, ovate, obovate
- elliptic, oblong, cordate, sagittate
- hastate, deltoid, reniform

**Leaf Margins/Tips:**
- acute, obtuse, acuminate, cuspidate
- mucronate, emarginate, truncate
- attenuate, cuneate

**Surface Textures:**
- glabrous, hairy, pubescent, tomentose
- villose, hirsute, scabrous
- smooth, rough, scaly
- glandular, sticky, waxy, glossy

**Positions:**
- exserted, included
- alternate, opposite, whorled
- basal, cauline, axillary
- terminal, lateral

**Orientations:**
- pendulous, erect, spreading
- reflexed, ascending, descending

## Description Structure Rules

### Sentence Count
- Minimum: 3 sentences
- Maximum: 6 sentences
- Typical: 4-5 sentences

### Required Components

**Sentence 1-2: Physical Description**
- Must include genus and species name
- Should include primary physical characteristics
- Use Jepson stem/trunk data if available
- Measurements with proper operators

**Sentence 3: Distribution**
- Counties where found (list up to 5, summarize if more)
- Elevation range with proper format
- Habitat types from source data

**Sentence 4: Features**
- Leaf characteristics from Jepson
- Other distinctive features
- Technical terms from source only

**Sentence 5 (optional): Reproductive Structures**
- Cone, flower, or fruit characteristics
- From Jepson description only
- Include measurements

**Sentence 6 (optional): External Range**
- Only if `distribution_outside_of_california` exists
- Must cite source: "According to [source], ..."

**Additional (optional): Notes**
- Only if `jepson_eflora_other_notes` exists
- Must cite: "According to Jepson eFlora, ..."

### Citation Requirements

**Always cite when using:**
- External distribution information
- Taxonomic notes
- Information not from Jepson description
- Status interpretations

**Citation format:**
```
✓ According to Jepson eFlora, [information]
✓ According to distribution data, [information]
✓ Based on [source], [information]
```

**Never cite:**
- Information directly from Jepson description field
- County lists from database
- Elevation ranges from database
- Habitat information from database

## Conservation Status Handling

### Status Codes - DO NOT INTERPRET

**Correct:**
```
✓ CRPR 1B.1
✓ Federal: Endangered
✓ State: Threatened
✓ Status: Not listed
```

**Incorrect:**
```
✗ "This rare plant..."
✗ "This endangered species..."
✗ "This critically imperiled..."
✗ "This uncommon plant..."
```

**Rule**: Display status codes exactly as provided, without interpretation or descriptive language.

## Validation Levels

### ERROR (Must Fix)
- Prohibited words present
- Prohibited phrases present
- Measurements without units
- Measurements without operators (when needed)
- Unsupported claims without citations
- Status codes interpreted as adjectives

### WARNING (Review Recommended)
- Sentence count outside range (not 3-6)
- Adjective patterns without source verification
- Very long sentences (>150 words)
- Terms not found in Jepson description

### INFO (For Review)
- Words not in Jepson but not prohibited
- Unusual patterns detected
- Potential issues for human review

## Common Mistakes

### Mistake 1: Subjective Language
```
✗ "This beautiful tree has stunning red bark"
✓ "Pinus jeffreyi has bark that is red-brown"
```

### Mistake 2: Vague Measurements
```
✗ "The trunk can reach up to 75 m"
✓ "The trunk is less than 75 m tall"
```

### Mistake 3: Uncited External Info
```
✗ "The species extends into Oregon and Nevada"
✓ "According to distribution data, the species' range extends Oregon and Nevada"
```

### Mistake 4: Status Interpretation
```
✗ "This rare and endangered plant..."
✓ Species has CRPR 1B.1 status (displayed in header, not description)
```

### Mistake 5: Missing Units
```
✗ "Trunk less than 75"
✓ "Trunk less than 75 m"
```

### Mistake 6: Unsupported Adjectives
```
✗ "The leaves are remarkably glossy"
✓ "The leaves are glossy" (only if "glossy" is in Jepson)
```

## Special Cases

### Missing Data Handling

**If no Jepson description:**
- Use basic taxonomic information only
- State family, plant type, distribution
- No fabricated characteristics

**If no distribution data:**
- Omit distribution sentence
- Or state "distribution data limited"

**If no habitat data:**
- Omit habitat from distribution sentence
- Don't invent or assume habitat

### Multiple Common Names

**Preferred:**
```
✓ common_name_1 as primary
✓ List common_name_2 in metadata only
```

### Varieties and Subspecies

**Format:**
```
✓ "Genus species var. variety"
✓ Include variety in heading
✓ Mention in description if relevant
```

### Hybrid Species

**Format:**
```
✓ Use × symbol if present
✓ "Genus × species"
✓ Mention hybrid origin only if in Jepson notes
```

## Quality Control Checklist

Before finalizing descriptions, verify:

- [ ] No prohibited words or phrases
- [ ] All measurements have units and operators
- [ ] Technical terms come from Jepson
- [ ] External information is cited
- [ ] Status codes not interpreted
- [ ] 3-6 sentences per description
- [ ] Consistent format across all descriptions
- [ ] No subjective language
- [ ] No unsupported claims

## Validation Tool Usage

### Run Validation

```bash
# Validate existing descriptions
python scripts/validate_batch.py output.md --report validation_report.md

# Check for errors only
python scripts/validate_batch.py output.md --errors-only
```

### Interpreting Reports

**Violation types in report:**
1. Prohibited Words - Remove immediately
2. Prohibited Phrases - Rewrite sentences
3. Measurement Issues - Add operators/units
4. Adjective Issues - Verify source
5. Sentence Count - Adjust length

### Spot Checking

```bash
# Generate review sample
python scripts/spot_check.py output.md --source input.csv --sample-size 100
```

Review checklist for each:
- Accuracy: Matches source?
- Completeness: All key features?
- Language: Objective and factual?
- Technical terms: From Jepson?
- Citations: Properly attributed?

## Configuration

Rules are defined in `config.yaml`:

```yaml
prohibited_words: [...]
prohibited_phrases: [...]
jepson_technical_terms: [...]
measurement_patterns: {...}
output:
  sentences_min: 3
  sentences_max: 6
```

To modify rules:
1. Edit `config.yaml`
2. Run validation on existing descriptions
3. Update this RULES.md document
4. Re-generate affected descriptions

## Examples

### Excellent Description

```
Pinus jeffreyi has a trunk less than 75 m tall and less than 2.6 m wide;
the mature crown is steeple-like. This species occurs in Siskiyou County
and Shasta County at elevations from 1000 to 2500 m in yellow pine forest
and red fir forest. The leaves are in bundles of 3, 12 to 23 cm long,
blue-green, persisting 5 to 8 years. The seed cones are 12 to 25 cm long,
yellow-brown, nearly sessile. According to Jepson eFlora, this species is
closely related to Pinus ponderosa but distinguished by glaucous leaves
and larger cones.
```

**Why excellent:**
- ✓ All information from source
- ✓ Proper measurements with operators
- ✓ Technical terms from Jepson
- ✓ External information cited
- ✓ Objective language throughout
- ✓ Consistent structure

### Poor Description (Multiple Violations)

```
This magnificent tree can tower up to 75 meters with beautiful blue-green
needles. It's quite rare in California and one of the most impressive conifers
in the Sierra Nevada. The stunning cones can reach 25 cm.
```

**Violations:**
- ✗ "magnificent" - prohibited word
- ✗ "can tower" - prohibited phrase
- ✗ "up to" - use "less than"
- ✗ "beautiful" - prohibited word
- ✗ "quite rare" - prohibited phrase
- ✗ "one of the most" - prohibited phrase
- ✗ "impressive" - prohibited word
- ✗ "stunning" - prohibited word
- ✗ "can reach" - use "less than"
- ✗ Sierra Nevada claim - not cited

## Enforcement

All descriptions MUST pass validation before being considered complete. A 100% pass rate is the goal for production use.

## References

- Jepson eFlora: https://ucjeps.berkeley.edu/eflora/
- SpeciesListPro Documentation: [link]
- PEP 8 Style Guide: https://pep8.org/

---

Last Updated: 2025-10-16
