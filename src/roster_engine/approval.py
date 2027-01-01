"""
approval.py: R20. A generated roster is only a DRAFT until the admin approves it.

Skeleton only.
Draft -> (admin edits, each one logged and re-checked) -> Approve -> Published
"""


def save_as_draft(result, role, days):
    """After generate_roster() succeeds, save the roster with status Draft.

    Tests: T3-28 (Draft + dashboard alert), T3-30 (staff cannot see drafts), T3-57
    """
    # Step 1: only save if result.ok (never save a half or invalid roster, T3-55)
    # Step 2: status = "Draft", save the shifts and the solve time
    # Step 3: the dashboard shows "Draft ready for review"
    raise NotImplementedError


def edit_draft(roster, action, staff, day, shift, admin):
    """Admin adds or removes one shift on a Draft.

    Tests: T3-31 to T3-35, T3-37, T3-45 to T3-47
    """
    # Step 1: only Draft rosters can be edited
    # Step 2: add or remove the shift
    # Step 3: log it: what changed, who, when                        (T3-35)
    # Step 4: re-check the roster with the rule checker              (T3-31, T3-32)
    #         an edit CAN break a rule (leave, double booking, hours);
    #         the broken cell and the rule are shown                 (T3-33, T3-34, T3-47)
    # TODO (team): T3-31 says "the engine re-solves". Decide: re-check only, or re-solve?
    raise NotImplementedError


def check(roster):
    """Run the independent rule checker and split the result into hard / soft.

    Tests: T3-07, T3-17, T3-32, T3-44, T3-51
    """
    # The checker is SEPARATE from the generator, so the generator doesn't grade its own work.
    # TODO (team): agree who owns the independent rule checker and its input format.
    raise NotImplementedError


def approve(roster, user):
    """Admin clicks Approve & Publish.

    Tests: T3-29, T3-33, T3-34, T3-36 to T3-39, T3-47
    """
    # Step 1: only an admin can approve; staff are refused          (T3-38)
    # Step 2: run check(roster)
    # Step 3: any hard violation -> blocked, stays Draft              (T3-33, T3-34, T3-47)
    # Step 4: 0 hard violations  -> status = "Published"              (T3-29, T3-36, T3-37)
    #         staff can now see their own shifts                      (T3-29)
    # Note: there is no other way to publish; a direct publish request is refused (T3-39)
    raise NotImplementedError


def set_rotation(role, rotation_length, user):
    """R07 setting page: Weekly or Monthly per role.

    Tests: T3-24, T3-26, T3-27, T3-57, T3-58
    """
    # Step 1: only an admin can change it                              (T3-26)
    # Step 2: empty choice -> rejected, old value kept                 (T3-27)
    # Step 3: save it; it stays saved after logout                     (T3-58)
    # Step 4: only NEW rosters use it; existing Drafts and Published
    #         rosters don't change                                     (T3-24, T3-57)
    raise NotImplementedError


def set_hours_limit(role, hours, user):
    """R21 setting: weekly hours limit per role.

    Tests: T3-43, T3-60, T3-62
    """
    # Step 1: 0, negative or blank -> rejected, old value kept          (T3-62)
    # Step 2: save it; each role keeps its own limit                    (T3-60)
    # Step 3: the next roster uses the new limit                        (T3-43)
    raise NotImplementedError
