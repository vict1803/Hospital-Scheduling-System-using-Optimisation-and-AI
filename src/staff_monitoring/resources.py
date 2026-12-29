"""R19: compare assigned headcount against shift-level staffing demand."""


def ward_resource_data(staff, assignments, requirements):
    by_id = {s.staff_id: s for s in staff}
    result = []
    for req in requirements:
        assigned = {a.staff_id for a in assignments
                    if a.shift.shift_id == req.shift.shift_id
                    and a.shift.ward == req.shift.ward
                    and not a.shift.on_call  # proposed: separate on-call from floor coverage
                    and a.staff_id in by_id and by_id[a.staff_id].role == req.role}
        count = len(assigned)
        result.append({'ward': req.shift.ward, 'shift_id': req.shift.shift_id,
                       'role': req.role, 'start': req.shift.start.isoformat(),
                       'end': req.shift.end.isoformat(), 'required': req.required_count,
                       'assigned': count, 'shortage': max(0, req.required_count - count),
                       'surplus': max(0, count - req.required_count)})
    return result
