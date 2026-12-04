from lib.types import BatchAction, RuleResult, RuleSpec


def summarize_rule(rule: RuleSpec, eligible_count: int, bad_ids: list[str]) -> RuleResult:
    if type(eligible_count) is not int or eligible_count < 0:
        raise ValueError("eligible_count must be a non-negative integer")
    ids = sorted(set(bad_ids))
    if len(ids) > eligible_count:
        raise ValueError("bad unit count exceeds eligible count")
    if eligible_count == 0:
        outcome, rate = "NO_DATA", None
        action = "WARN" if rule.severity == "WARN" else "HOLD"
    else:
        rate = (eligible_count - len(ids)) / eligible_count
        outcome = "PASS" if (eligible_count-len(ids))*100 >= rule.threshold*eligible_count else "FAIL"
        action = "PASS" if outcome == "PASS" else rule.action
    return RuleResult(rule.rule_id, eligible_count, ids, rate, outcome, rule.severity, action)


def decide_action(results: list[RuleResult]) -> BatchAction:
    rank = {"PASS": 0, "WARN": 1, "QUARANTINE": 2, "HOLD": 3}
    return max((r.action for r in results), key=rank.__getitem__, default="PASS")
