"""Ma'lumotnomalar: hududlar, filiallar, fanlar."""
from .branches import BRANCHES, Branch, branch, branch_by_name, branches_of
from .levels import LEVELS, Level, level
from .regions import DISTRICTS, REGIONS, District, Region, district, region
from .subjects import EXAM_LANGS, SUBJECTS, Subject, subject

__all__ = [
    "BRANCHES", "Branch", "branch", "branch_by_name", "branches_of",
    "DISTRICTS", "REGIONS", "District", "Region", "district", "region",
    "EXAM_LANGS", "SUBJECTS", "Subject", "subject",
    "LEVELS", "Level", "level",
]
