from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class HourRule:
    project_type: str
    project_size: str
    phase: str
    product: str
    discipline: str
    base_hours: float

@dataclass
class Adjustment:
    phase: str
    product: str
    discipline: str
    value: float
    note: str = ""

# Constants
PROJECT_TYPES = ['public_space', 'infrastructure']
PROJECT_SIZES = ['small', 'medium', 'large']
PHASES = ['exploration', 'preparation', 'execution']
PHASE_ORDER = {'exploration': 1, 'preparation': 2, 'execution': 3}

PRODUCTS_PER_PHASE = {
    'exploration': ['feasibility-analysis', 'VO-design'],
    'preparation': ['design-DO', 'specifications'],
    'execution': ['work-preparation', 'supervision', 'handover-documentation']
}

DISCIPLINES = ['civil', 'traffic']