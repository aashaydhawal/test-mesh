from test_mesh.fixtures import fixture

"""
When spec.loader.exec_module(module) runs, Python reads the file from top to bottom,
but it does not execute the body of the functions.Instead,
it reads the function definition headers (def get_user():)
and compiles them into executable function objects in memory.
The code inside the function (return "Aashay") is asleep.
It will only run when someone explicitly adds parentheses () to it later.

However, there is one massive EXCEPTION: Decorators are executed immediately during exec_module!

When Python reads the file from top to bottom and encounters this block:
    @fixture
    def get_user():
        return "Aashay"

Python interprets the @ symbol as an immediate command. It says: "Okay, I am creating a function object named get_user.
But because it has @fixture on top of it, I must immediately pass this new function object into the fixture() function right now.
"So, during exec_module, your fixture(func) function runs automatically.
The body of get_user() does not run, but the decorator registration code does.
"""


@fixture
def get_user():
    return "Aashay"


def test_lowercase(get_user):
    assert get_user.lower() == "aashay"


# An internal helper function (Should be ignored!)
def hello_user(name):
    print(f"hello {name}!")
