FIXTURE_REGISTRY = dict()


def fixture(func):
    FIXTURE_REGISTRY[func.__name__] = func
    return func
