"""Static checks for declarations. This module does not schedule or run workflows."""
from __future__ import annotations

PHASES = {f'P{number:02d}' for number in range(1, 12)}
GATED = {'P02', 'P03', 'P04', 'P05', 'P06', 'P07', 'P08', 'P09'}


def audit_metadata(manifest: dict, graph: dict, workflows: dict[str, dict]) -> list[str]:
    errors: list[str] = []

    def phase_index(data, label):
        index = {}
        rows = data.get('phases') if isinstance(data, dict) else None
        if not isinstance(rows, list):
            errors.append(f'{label}: phases must be a list')
            return index
        for row in rows:
            identifier = row.get('id') if isinstance(row, dict) else None
            if not isinstance(identifier, str) or identifier not in PHASES or identifier in index:
                errors.append(f'{label}: unknown or duplicate phase ID')
            else:
                index[identifier] = row
        if set(index) != PHASES:
            errors.append(f'{label}: must declare exactly P01 through P11')
        return index

    phases = phase_index(manifest, 'manifest')
    graph_phases = phase_index(graph, 'phase graph')
    path_by_id = {row['id']: row['path'] for row in manifest.get('workflows', []) if 'id' in row and 'path' in row}

    entry = graph.get('entry_workflow')
    if not isinstance(entry, str) or entry not in path_by_id:
        errors.append('phase graph: entry_workflow is not registered')
    elif phases.get('P01', {}).get('workflow') != entry:
        errors.append('phase graph: entry_workflow must be the P01 workflow')

    transitions = graph.get('transitions')
    if not isinstance(transitions, list) or not transitions:
        errors.append('phase graph: transitions must be a nonempty list')
    else:
        for index, row in enumerate(transitions):
            label = f'transition[{index}]'
            if not isinstance(row, dict):
                errors.append(f'{label}: transition must be a mapping')
                continue
            for field in ('from', 'to'):
                value = row.get(field)
                if not isinstance(value, str) or value not in graph_phases or value == 'P11':
                    errors.append(f'{label}: invalid {field} phase')
            via = row.get('via')
            if via is not None and (not isinstance(via, str) or via not in path_by_id):
                errors.append(f'{label}: via is not a registered workflow')
            if not isinstance(row.get('condition'), str) or not row['condition'].strip():
                errors.append(f'{label}: condition is required')
    canonical_paths = {row['id']: row['path'] for row in manifest.get('canonical', []) if 'id' in row and 'path' in row}
    kinds = {
        'rules': {row['id'] for row in manifest.get('canonical', []) if row.get('kind') == 'rule'},
        'references': {row['id'] for row in manifest.get('references', [])},
        'schema': {row['id'] for row in manifest.get('contracts', []) if str(row.get('id', '')).startswith('zs.schema.')},
        'skill': set(canonical_paths),
    }

    def known(value, allowed, label, *, allow_single=False):
        entries = [value] if allow_single and isinstance(value, str) else value
        if not isinstance(entries, list):
            errors.append(f'{label}: expected a list of registered IDs')
            return set()
        if any(not isinstance(item, str) or item not in allowed for item in entries):
            errors.append(f'{label}: unknown reference')
        return {item for item in entries if isinstance(item, str) and item in allowed}

    def io(workflow_id):
        payload = workflows.get(workflow_id)
        if not isinstance(payload, dict):
            errors.append(f'{workflow_id}: workflow is not registered for IO checks')
            return set(), set(), set()
        required = known(payload.get('consumes_required'), kinds['schema'], f'{workflow_id} consumes_required')
        any_of = known(payload.get('consumes_any'), kinds['schema'], f'{workflow_id} consumes_any')
        produced = known(payload.get('produces'), kinds['schema'], f'{workflow_id} produces')
        return required, any_of, produced

    def check_io(source, target, via, label):
        source_out = io(source)[2]
        available = source_out
        if via is not None:
            bridge_required, bridge_any, bridge_out = io(via)
            missing = [item for item in bridge_required if item not in source_out]
            if missing:
                errors.append(f'{label}: bridge requires unavailable input {sorted(missing)}')
            if bridge_any and not bridge_any & source_out:
                errors.append(f'{label}: bridge requires one of {sorted(bridge_any)}')
            available = bridge_out
        target_required, target_any, _ = io(target)
        missing = [item for item in target_required if item not in available]
        if missing:
            errors.append(f'{label}: required input unavailable {sorted(missing)}')
        if target_any and not target_any & available:
            errors.append(f'{label}: requires one of {sorted(target_any)}')

    for row in transitions if isinstance(transitions, list) else []:
        if not isinstance(row, dict):
            continue
        source = phases.get(row.get('from'), {}).get('workflow')
        target = phases.get(row.get('to'), {}).get('workflow')
        if not isinstance(source, str) or not isinstance(target, str):
            continue
        label = f'{row["from"]} -> {row["to"]}'
        check_io(source, target, row.get('via'), label)

    outgoing: dict[str, set[str]] = {phase: set() for phase in graph_phases}
    for row in transitions if isinstance(transitions, list) else []:
        if isinstance(row, dict) and row.get('from') in outgoing and row.get('to') in graph_phases:
            outgoing[row['from']].add(row['to'])
    pending = dict(outgoing)
    while pending:
        leaves = {item for item, targets in pending.items() if not targets}
        if not leaves:
            errors.append('phase graph: cyclic transitions')
            break
        pending = {item: targets - leaves for item, targets in pending.items() if item not in leaves}

    dependencies = {}
    for identifier, row in graph_phases.items():
        dependencies[identifier] = known(row.get('depends_on', []), graph_phases, f'{identifier} depends_on')
        optional = known(row.get('optional_depends_on', []), graph_phases, f'{identifier} optional_depends_on')
        if dependencies[identifier] & optional:
            errors.append(f'{identifier}: required and optional dependencies overlap')
        if identifier not in phases:
            continue
        registered = phases[identifier]
        for field in ('depends_on', 'optional_depends_on'):
            if field in registered and registered[field] != row.get(field, []):
                errors.append(f'{identifier}: graph and manifest {field} disagree')
        workflow = registered.get('workflow')
        skill = registered.get('skill')
        entry = registered.get('entry') or (canonical_paths.get(skill) if isinstance(skill, str) else None)
        if row.get('entry') != entry or row.get('name') != registered.get('name') or row.get('status') != registered.get('status'):
            errors.append(f'{identifier}: graph and manifest phase metadata disagree')
        if row.get('workflow') != (path_by_id.get(workflow) if isinstance(workflow, str) else None):
            errors.append(f'{identifier}: graph and manifest workflow references disagree')
        if workflow is not None and (not isinstance(workflow, str) or workflow not in workflows or workflows[workflow].get('phase') != identifier):
            errors.append(f'{identifier}: registered workflow does not declare this phase')

    pending = dependencies.copy()
    while pending:
        leaves = {item for item, deps in pending.items() if not deps}
        if not leaves:
            errors.append('phase graph: cyclic phase dependencies')
            break
        pending = {item: deps - leaves for item, deps in pending.items() if item not in leaves}

    for identifier, workflow in workflows.items():
        truth = workflow.get('source_of_truth')
        if truth is not None and truth != 'zs.graph.phases':
            errors.append(f'{identifier}: source_of_truth must be zs.graph.phases')
        if workflow.get('id') != identifier:
            errors.append(f'{identifier}: YAML ID does not match registry')
        phase = workflow.get('phase')
        if phase is not None and (not isinstance(phase, str) or phases.get(phase, {}).get('workflow') != identifier):
            errors.append(f'{identifier}: phase is unknown or registered to another workflow')
        rules = workflow.get('rules', [])
        requires_authorization = identifier == 'zs.workflow.core-loop' or isinstance(phase, str) and phase in GATED
        if requires_authorization and (not isinstance(rules, list) or 'zs.rules.authorization' not in rules):
            errors.append(f'{identifier}: missing authorization rule declaration')
        steps = workflow.get('steps')
        if not isinstance(steps, list) or not steps or not all(isinstance(step, dict) for step in steps):
            errors.append(f'{identifier}: workflow steps must be a nonempty list of mappings')
            continue
        for label, block in [(identifier, workflow), *((f'{identifier} step {i}', step) for i, step in enumerate(steps, 1))]:
            if 'next' in block:
                destinations = known(block['next'], graph_phases, f'{label} next', allow_single=True)
                if isinstance(phase, str) and phase in outgoing and phase != 'P01' and not destinations <= outgoing[phase]:
                    errors.append(f'{label}: next destination not declared in phase graph')
            for field, ids in kinds.items():
                if field in block:
                    allowed = ids | set(path_by_id) if field == 'references' else ids
                    known(block[field], allowed, f'{label} {field}', allow_single=field in ('schema', 'skill'))
            for field in ('consumes', 'consumes_required', 'consumes_any', 'produces'):
                if field in block:
                    known(block[field], kinds['schema'], f'{label} {field}')
            for field in ('correlation', 'handoff'):
                if field in block:
                    known(block[field], set(path_by_id), f'{label} {field}', allow_single=True)
    return errors
