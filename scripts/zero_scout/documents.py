from __future__ import annotations

from .assets import load_inventory, summarize, validate_inventory
from .candidates import load_candidates, summarize as summarize_candidates, validate_candidates
from .correlations import load_correlations, summarize as summarize_correlations, validate_correlations
from .cleanups import load_cleanups, summarize as summarize_cleanups, validate_cleanups
from .findings import load_findings, render_finding, summarize as summarize_findings, validate_findings
from .leads import load_leads, summarize as summarize_leads, validate_leads
from .sessions import load_sessions, summarize as summarize_sessions, validate_sessions
from .submissions import load_submissions, summarize as summarize_submissions, validate_submissions
from .surfaces import load_surface_map, summarize as summarize_surfaces, validate_surface_map
from .validations import load_validations, summarize as summarize_validations, validate_validations

VALIDATORS = {
    "assets": ("validate an asset inventory file", load_inventory, validate_inventory, summarize),
    "surfaces": ("validate a surface map file", load_surface_map, validate_surface_map, summarize_surfaces),
    "candidates": ("validate a candidate inventory file", load_candidates, validate_candidates, summarize_candidates),
    "correlations": ("validate a correlation record file", load_correlations, validate_correlations, summarize_correlations),
    "leads": ("validate a source lead inventory file", load_leads, validate_leads, summarize_leads),
    "validations": ("validate a validation record file", load_validations, validate_validations, summarize_validations),
    "sessions": ("validate an access session inventory file", load_sessions, validate_sessions, summarize_sessions),
    "cleanups": ("validate a cleanup record file", load_cleanups, validate_cleanups, summarize_cleanups),
    "submissions": ("validate a submission inventory file", load_submissions, validate_submissions, summarize_submissions),
    "findings": ("validate a finding file", load_findings, validate_findings, summarize_findings),
}
