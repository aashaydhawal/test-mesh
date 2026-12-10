# sample test function to mimic executing functions starting with
# prefix - test


def test_add_feature():
    assert 2 + 2 == 4


def test_wrong_calculation():
    assert 2 + 4 == 5, "Wrong Calculation"


def test_multiplication():
    assert 2 * 5 == 10


def test_zero_division():
    assert 10 // 0 == 0, "Zero Division Error"


# An internal helper function (Should be ignored!)
def _calculate_auth_hash():
    return "xyz123"


# A global string variable (Should be ignored!)
ENVIRONMENT = "staging"
