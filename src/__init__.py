"""Species Description Generator

A tool for generating accurate, factual species descriptions from SpeciesListPro database records.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum


class ValidationSeverity(Enum):
    """Severity levels for validation issues"""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class SpeciesRecord:
    """Input data model for a species record from SpeciesListPro"""

    # Taxonomic information
    full_name: str
    genus: str
    species: str
    variety: Optional[str] = None
    common_name_1: Optional[str] = None
    common_name_2: Optional[str] = None
    family: Optional[str] = None

    # Classification
    plant_type: Optional[str] = None
    native: Optional[str] = None
    monocot_dicot: Optional[str] = None

    # Conservation status
    california_rare_plant_rank: Optional[str] = None
    global_rank: Optional[str] = None
    state_rank: Optional[str] = None
    federal_listing_status: Optional[str] = None
    state_listing_status: Optional[str] = None

    # Distribution
    counties: List[str] = field(default_factory=list)
    elevation_range: Optional[str] = None
    habitat: Optional[str] = None
    distribution_outside_of_california: Optional[str] = None
    bioregional_distributions: Optional[str] = None

    # Descriptions
    jepson_description: Optional[str] = None
    jepson_eflora_other_notes: Optional[str] = None

    # Synonyms
    synonyms: List[str] = field(default_factory=list)

    # Additional attributes
    usace_wetland_status: Optional[str] = None
    flowering_time: Optional[str] = None
    ipc_listed_weed: Optional[str] = None

    def __post_init__(self):
        """Validate required fields"""
        if not self.genus or not self.species:
            raise ValueError(f"Genus and species are required for record: {self.full_name}")


@dataclass
class SpeciesDescription:
    """Output data model for a generated species description"""

    # Source record
    record: SpeciesRecord

    # Generated text
    description_text: str

    # Metadata
    sentence_count: int = 0
    word_count: int = 0
    validation_passed: bool = False

    # Parsed Jepson data used in generation
    parsed_jepson: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Calculate metadata"""
        if self.description_text:
            self.sentence_count = self.description_text.count('.') + \
                                self.description_text.count('!') + \
                                self.description_text.count('?')
            self.word_count = len(self.description_text.split())


@dataclass
class ValidationIssue:
    """A single validation issue"""
    severity: ValidationSeverity
    message: str
    location: Optional[str] = None  # e.g., "sentence 2", "word 15"
    suggestion: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of validating a species description"""

    passed: bool
    issues: List[ValidationIssue] = field(default_factory=list)

    # Statistics
    error_count: int = 0
    warning_count: int = 0
    info_count: int = 0

    def add_issue(self, severity: ValidationSeverity, message: str,
                  location: Optional[str] = None, suggestion: Optional[str] = None):
        """Add a validation issue and update counts"""
        issue = ValidationIssue(severity, message, location, suggestion)
        self.issues.append(issue)

        if severity == ValidationSeverity.ERROR:
            self.error_count += 1
            self.passed = False
        elif severity == ValidationSeverity.WARNING:
            self.warning_count += 1
        elif severity == ValidationSeverity.INFO:
            self.info_count += 1

    def get_summary(self) -> str:
        """Get a summary string of validation results"""
        status = "PASSED" if self.passed else "FAILED"
        return (f"Validation {status}: "
                f"{self.error_count} errors, "
                f"{self.warning_count} warnings, "
                f"{self.info_count} info")


__all__ = [
    'SpeciesRecord',
    'SpeciesDescription',
    'ValidationResult',
    'ValidationIssue',
    'ValidationSeverity',
]
