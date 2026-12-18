- If we know the module name ahead of time -> we can import it as import <filename>
- What if have to load or want to discover files at runtime, not knowing the files to be imported before hand ? ex - in case of custom test runner
- TO IMPORT files DYNAMICALLY at RunTIME - we do the following:

## stage - 1: Dynamic Module loading
    from importlib
    1. spec = importlib.util.spec_from_file_location(file_path.stem, file_path)
    
        - Creates a MODULESpec (a blueprint) -> Here is a file on disk at file_path, and when you load it, give it the internal module name file_path.stem (e.g., 'test_sample').
        
    2.  if spec is None or spec.loader is None:
            raise ImportError(f"Could not load module from {_file}")
        Did Python create a specification?
                        ↓
                    spec != None

        Does that specification know how to load the module?
                        ↓
                spec.loader != None
                
    3. module = importlib.util.module_from_spec(spec)
        - Allocates a blank, empty module object in RAM based on that blueprint. At this point, none of the code inside the test file has run yet.
        
    4. spec.loader.exec_module(module)
        - Executes the test file from top to bottom inside that blank module namespace:
           	1. Standard def test_... functions are compiled into sleeping function objects in RAM (their bodies do not run yet).
           	2. Crucial moment: Any @fixture decorators are evaluated immediately during exec_module(), silently registering those fixture functions into FIXTURE_REGISTRY.

## stage - 2: Reflection & Extraction (inspect.getmembers)
    functions = inspect.getmembers(module, inspect.isfunction)
    for name, func in functions:
    try :
        # inspect object contains structured information about the
        # function's parameters
        # print(inspect.signature(func))
        sig = inspect.signature(func)
        argument_names = list(sig.parameters.keys())  # Returns: ['get_user']
        # print(f"arg names - {argument_names}")
        if name.startswith("test_"):
    
    1. Now that module is alive in memory, it contains imports (fixture), helper functions, global variables, and test functions.
        - inspect.getmembers(module, inspect.isfunction): Scans every attribute attached to module and filters out anything that isn't a Python function (ignoring strings, dicts, classes, etc.). It returns a list of (name_string, function_object) pairs.
        
        - if not name.startswith("test_"): Skips @fixture functions and private helpers (like _setup_data) so the runner only executes actual test cases.

## stage - 3: Dependency Injection (inspect.signature + FIXTURE_REGISTRY)
        sig = inspect.signature(func)
        argument_names = list(sig.parameters.keys())  # Returns: ['get_user']
        # print(f"arg names - {argument_names}")

        if name.startswith("test_"):
                        kwargs = dict()
                        for arg_name in argument_names:
                            # print(f"FIXTURE_REGISTRY - {FIXTURE_REGISTRY}")
                            if arg_name in FIXTURE_REGISTRY:
                                fixture_func = FIXTURE_REGISTRY[arg_name]
                                kwargs[arg_name] = fixture_func()
                                print(f"kwargs - {kwargs}")
                        func(**kwargs)


        If a test is defined as def test_admin_access(admin_user):, Python will throw a TypeError if you call func() with empty parentheses. The runner acts as a middleman to satisfy those parameters:
            1. inspect.signature(func): Inspects the function's parameter list and extracts the argument names as plain strings (['admin_user']).
            
            2. Phonebook Lookup (if param_name in FIXTURE_REGISTRY): Checks if the requested parameter string matches a registered fixture key.
            
            3. Resolving the Value (FIXTURE_REGISTRY[param_name]()): Pulls the sleeping fixture function object out of the dictionary and adds () to execute it. Whatever that fixture returns (e.g., {"role": "admin"}) is saved in kwargs under the key 'admin_user'.

    MORE EXPLANATION - 
    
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


    Again, how does we execute a function with parameters ??

        - 2 files to consider:
            - fixtures.py
                FIXTURE_REGISTRY = dict()
                def fixture(func):
                    FIXTURE_REGISTRY[func.__name__] = func
                    return func
                    
            - test_feature2.py
                @fixture
                def get_user():
                    return "Aashay"
                
                def test_lowercase(get_user):
                    assert get_user.lower() == "aashay"

        Explanation again - 
            - When runner.py loads the testfile(test_feature2.py), Python reads from top to bottom
                - The fixture decorator runs immidiately, Python passes get_user function object into fixture(func)
                - func.__name__ reads the function's name as a plain string: "get_user"
                - FIXTURE_REGISTRY["get_user"] = func saves the unexecuted function object inside the dictionary.
                    - As of now, it looks like - 
                        - FIXTURE_REGISTRY = {
                            "get_user": <function get_user at 0x104b322a0>  # Sleeping code! Has NOT returned "Aashay" yet.
                        }
                        Note - get_user has not run yet

            - When runner.py runs test_lowercase:
                - It finds the test function
                    def test_lowercase(get_user):
                        assert get_user.lower() == "aashay"
                - Inside test_lowercase, get_user is not a function—it is just an empty parameter slot waiting for a value. Your runner.py fills that slot in three steps:
                    - Read the parameter name (inspect.signature):
                        sig = inspect.signature(func) -> sig.parameters.keys() gives: ['get_user']

                        runner now knows test_lowercase needs one argument, and its name is the string "get_user"
                    - Look up and run the fixture (FIXTURE_REGISTRY)
                        kwargs = {}
                        for param_name in sig.parameters.keys():      # param_name is "get_user"
                            if param_name in FIXTURE_REGISTRY:        # True! Found "get_user" in   the dictionary
                            fixture_func = FIXTURE_REGISTRY["get_user"]  # Grabs <function get_user>
                            kwargs[param] = fixture_func()   # Adds () to RUN it -> gets "Aashay"

                            Now, the kwargs looks like -
                                kwargs = {"get_user": "Aashay"}

                    - Inject the value into the test(func(**kwargs))
                        - func(**kwargs) - kwargs gets unpacked here

            NOTE: the decorated fixture function's name (def get_user():) must exactly match the parameter name (def test_lowercase(get_user):)

            1. The Key Creator (@fixture): When @fixture runs on def get_user():, it saves the function in FIXTURE_REGISTRY using func.__name__ as the key:python
                FIXTURE_REGISTRY["get_user"] = <function get_user>
            
            2. The Key Looker (inspect): When your runner inspects def test_lowercase(get_user):, inspect.signature reads the parameter name as the string "get_user", and searches the dictionary for that exact string:
                if "get_user" in FIXTURE_REGISTRY:

            Failing to do so - let param name be "user"
                inspect would search FIXTURE_REGISTRY for "user", fail to find it, leave kwargs empty, and Python would crash with TypeError: missing 1 required positional argument: 'user'.
                        

## Significance of PyProject.toml
    - It's a plain text file at the root of a Python project that describes the project to Python's tools.
    - Similar to Go.mod file
    - It holds:
    
        - Identity: the project's name, version and which Python versions it supports.
        - Build instructions: which tool turns the folder into an installable package.
        - Dependencies: what the project needs to run. In v0.3 you'll list FastAPI, Postgres drivers and so on here.
        - Tool settings: configuration for ruff, your type checker and pytest. Your project rules require ruff and a type checker from day one, and they read their config from this file.
    - Why you need it
        pip install -e . has no idea what "this folder" is until it finds pyproject.toml. That command is what makes import test_mesh work from any directory. Later, in Dockerfile and Jenkins pipeline will install this project the same way, so every environment sets itself up from the same file.

## Folder Structure 
    Each level has a different job:
    
    test-mesh/            <- the project (repo root): tests, docs, pyproject.toml
      src/                <- a container: "the importable code lives under here"
        test_mesh/        <- the package: its name is what you type after `import`
          runner.py

    The proposed project/src/files is where I initially started, and it's why I have hit the problem. Python imports by folder name, so if the files sit directly in src/, the package is called src. That's the name that broke your imports and confused the install tools. The package needs a folder whose name is what you want to type in your imports.

## What a virtual environment is: 
    A private folder holding its own copy of Python plus whatever packages you install for this project. It keeps test-mesh's packages separate from everything else on the system, so versions never clash and  Dockerfile can rebuild the same setup later.

    To Create and use the same, inside parent project folder:
         - python3.15 -m venv .tmeshvenv
         - source .tmeshvenv/bin/activate

        Note - tmeshvenv is the virtual environment name

    To install dependencies -
        - pip install -e .

    Note - Python can only import a folder whose name is a valid identifier, so a hyphenated folder can't be imported.


## Directory Structure-
    test-mesh/                  <- 1. the repo root (hyphen): the project folder
      pyproject.toml            <- 2. inside it, name = "test-mesh": the project's name for pip
      src/
        test_mesh/              <- 3. the package (underscore): what Python imports
          __init__.py
          runner.py ...
      tests/
      docs/

    What	                        Spelled	    Used for
    
    Repo folder (the parent one)	test-mesh	Where I work, run git, activate the venv. Python never looks at its name.
    
    Project name in pyproject.toml	test-mesh	The name pip uses: "Successfully installed test-mesh-0.1.0".
    
    Package folder inside src/	    test_mesh	The name in your code: import test_mesh, from test_mesh.fixtures import ….

    The third one is the one which matters for "IMPORTS"