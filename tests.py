import math

import calc


def test_net_certificates_2026():
    result = calc.net_certificates_per_tonne(2026)["net"]
    assert math.isclose(result, 3.3671, abs_tol=0.0001), f"Expected 3.3671, got {result}"


def test_cost_per_tonne_2026_quarters():
    q1 = calc.cost_per_tonne(2026, "Q1")["cost_per_tonne_eur"]
    q2 = calc.cost_per_tonne(2026, "Q2")["cost_per_tonne_eur"]
    q3 = calc.cost_per_tonne(2026, "Q3")["cost_per_tonne_eur"]
    assert math.isclose(q1, 253.74, abs_tol=0.005), f"Q1 expected 253.74, got {q1}"
    assert math.isclose(q2, 253.48, abs_tol=0.005), f"Q2 expected 253.48, got {q2}"
    assert math.isclose(q3, 277.18, abs_tol=0.005), f"Q3 expected 277.18, got {q3}"


def test_cost_per_tonne_2026_q4_raises():
    try:
        calc.cost_per_tonne(2026, "Q4")
    except ValueError as exc:
        assert "Q4" in str(exc), f"Expected 'Q4' in error message, got: {exc}"
    else:
        raise AssertionError("Expected ValueError for Q4")


def test_cost_per_tonne_2027_q1_raises():
    # A 2027 import must never reuse the 2026 Q1 price: no 2027-Q1 price exists yet.
    try:
        calc.cost_per_tonne(2027, "Q1")
    except ValueError as exc:
        assert "2027-Q1" in str(exc), f"Expected '2027-Q1' in error message, got: {exc}"
    else:
        raise AssertionError("Expected ValueError for 2027 Q1")


def test_net_certificates_2027_raises_cscf():
    try:
        calc.net_certificates_per_tonne(2027)
    except ValueError as exc:
        assert "cscf" in str(exc), f"Expected 'cscf' in error message, got: {exc}"
    else:
        raise AssertionError("Expected ValueError for 2027")


def test_net_certificates_2030_raises():
    try:
        calc.net_certificates_per_tonne(2030)
    except ValueError:
        return
    raise AssertionError("Expected ValueError for 2030")


def test_cbam_factor_override_2026():
    original = calc.DATA["constants"]["cbam_factor"]["value"]["2026"]
    try:
        calc.DATA["constants"]["cbam_factor"]["value"]["2026"] = 1.00
        result = calc.net_certificates_per_tonne(2026)["net"]
        assert math.isclose(result, 3.3330, abs_tol=0.0001), f"Expected 3.3330, got {result}"
    finally:
        calc.DATA["constants"]["cbam_factor"]["value"]["2026"] = original


if __name__ == "__main__":
    tests = [
        test_net_certificates_2026,
        test_cost_per_tonne_2026_quarters,
        test_cost_per_tonne_2026_q4_raises,
        test_cost_per_tonne_2027_q1_raises,
        test_net_certificates_2027_raises_cscf,
        test_net_certificates_2030_raises,
        test_cbam_factor_override_2026,
    ]
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as exc:
            print(f"FAIL {test.__name__}: {exc}")