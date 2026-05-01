from rules.adjacency import get_adjacency_score, get_zone, ADJACENCY_SCORES, SOCIAL_ZONE, INTIMATE_ZONE, SERVICE_ZONE
from rules.room_sizes import get_room_area, get_room_min_dims, get_ideal_ratio, snap_to_grid
from rules.setbacks import compute_usable_area, validate_setbacks, UsableArea
from rules.validation import run_full_validation, ValidationReport, ValidationResult
