from test_mesh.fixtures import fixture

# Explicitly type hint user_data as containing string keys,
# and values that can be either a str OR an int.
user_data: dict[str, str | int] = {"name": "aashay", "status": "lubu litchu"}


@fixture
def get_user_details():
    user_data["name"] = "Aashay"
    user_data["status"] = "lubu litchu, lubu lala"
    user_data["age"] = user_data.get("age", 37)
    return user_data


def test_user_details(get_user_details):
    age_after_3years = get_user_details["age"] + 3
    assert "litchu" in get_user_details["status"]
    assert "lala" in get_user_details["status"]
    assert age_after_3years == 40
