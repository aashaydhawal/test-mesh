## Why Python Imports Break (And How We Fixed Them in test-mesh)

    The short version
        - Python finds import something only by searching a list of folders called sys.path (think of it as Python's Approved Search Folders).
        - If the thing you import is not visible from one of those folders, you get ModuleNotFoundError.
        - The first folder on that list depends on how you launch Python. That is why the same import worked one way and failed the other.
        - The permanent fix is to make the project a real, installed package with a proper name, and to import it by that name only.

    1. Where Python looks: sys.path
    
        When Python sees from test_mesh.fixtures import fixture, it does not search the whole computer. It checks sys.path, roughly:
        
        A first folder that depends on how you launched it (see below).
        Python's standard library.
        The site-packages folder of the Python you launched. When a virtual environment is active, python is the venv's Python, so this is the venv's site-packages.

            check - python -c "import sys; print('\n'.join(sys.path))"

    2. The first folder: direct file vs -m
        How you launch	                                           First folder on sys.path
        
        python src/test_mesh/runner.py (a file path)	   the script's own folder, src/test_mesh/
        python -m test_mesh.runner (a module name)	       the folder you are standing in (run it from the repo root)
        
        Why the old layout broke with a direct run
        
        Old layout: code lived directly in src/, and imports said from src.fixtures import ....
        
        python src/runner.py put src/ first on the list.
        Python was already standing inside src/, looking for a folder called src inside it. There is no src/src/, so: ModuleNotFoundError: No module named 'src'.
        Why -m worked
        python -m src.runner from the project root put the root first on the list.
        The root contains src/, so src.fixtures was visible. It worked only because of where I was standing.

    3. The proper fix: an installed package
    
        Four pieces work together.
        
        3.1 A real package folder
        
                test-mesh/                 <- repo root (project folder)
                  pyproject.toml
                  src/                     <- container: "importable code lives under here"
                    test_mesh/             <- the PACKAGE: its name is what you type after `import`
                      __init__.py          <- empty file; marks the folder as a package
                      runner.py
                      executor.py
                      models.py
                      fixtures.py
                  tests/
                  docs/

                  
            Three names, three different jobs:
            
            What	                             Spelled	               Used for
            Repo folder	                         test-mesh	    Where I work: cd, git, activate the venv.  Python ignores this name.
            
            Project name in pyproject.toml	     test-mesh	    The name pip uses ("Successfully installed test-mesh-0.1.0").
            
            Package folder inside src/	         test_mesh	    The name in code: import test_mesh, from test_mesh.fixtures import ...

            A hyphen is not valid in a Python name (it reads as "minus"), so the package folder must use an underscore. A folder named src/test-mesh cannot be imported.

        3.2 pyproject.toml (the project's ID card)
        
            A text file at the repo root that tells Python's tools what the project is and how to build it. Minimum for now:

                [build-system]
                requires = ["setuptools>=61"]
                build-backend = "setuptools.build_meta"
                
                [project]
                name = "test-mesh"
                version = "0.1.0"
                requires-python = ">=3.11"

            Later it will also hold dependencies (FastAPI, etc.) and settings for ruff, the type checker and pytest. Docker and Jenkins will install the project from this same file.

        3.3 A virtual environment (a private Python for this project)
            python3.15 -m venv .tmeshvenv
            source .tmeshvenv/bin/activate     # needed again in EVERY new terminal
            which python                       # must end in .tmeshvenv/bin/python

            Add .tmeshvenv/ and *.egg-info/ and __pycache__/ to .gitignore.
            Point the editor's interpreter at .tmeshvenv/bin/python.

        3.4 pip install -e . (register the project)
                pip install -e .
                pip install -e ".[dev]" -> incase a specific catgory of dependencies needs to be installed
            
            . means "this folder" (the one with pyproject.toml).
            -e means editable: pip does not copy my code. It leaves a small file whose name starts with __editable__ in the venv's site-packages, pointing at my src/ folder.
            So test_mesh is findable from any folder, as long as the venv is active. Edits to my code take effect immediately, with no reinstall.
            This applies to the venv only, not to the whole computer. A system Python outside the venv will not find it.

        4. Rules I follow now
            - Import by the package name only: test_mesh. Never write src. in an import. src/ is just a container folder, not part of any name.
            - Use absolute imports everywhere (from test_mesh.models import TestStatus), including inside the package. One style, same behaviour however a file is launched.
                - Relative imports (from .models import ...) only work inside the package and fail when a file is run directly.
                - Test files in tests/ are outside the package, so for them absolute is the only option.
            - Run the tool with "python -m test_mesh.runner tests/". It is the standard way to run a module inside a package.

        5. The trap I hit: one file imported under two names
        
            My sample tests said from src.test_mesh.fixtures import fixture (a leftover src. prefix) while the runner said from test_mesh.fixtures import ....
            
            - Under -m from the repo root, both names resolved, so nothing crashed.
            - But to Python they are two different modules, loaded twice from the same file, each with its own FIXTURE_REGISTRY dictionary. The test files registered fixtures in one dictionary and the runner read from the other, which is empty.
            - With a direct run, the root was not on the search path, so src.test_mesh... failed loudly. That was a lucky crash.
        6. Layman version
            src.test_mesh.fixtures = directions from where you stand ("go into src, then...").
            test_mesh.fixtures = an address in the city directory. pip install -e . put the project in the directory for this virtual environment.
            Directions only work from the right starting point. The address works from anywhere.

            From the repo root, both of these should give the same results:
                python3.15 -m test_mesh.runner tests/
                python3.15 src/test_mesh/runner.py

            Check the pointer file exists:
                ls .tmeshvenv/lib/*/site-packages | grep -i mesh
            Turn the venv off (deactivate) and repeat the /tmp check with plain python3: it should fail, because the system Python never saw the install.


## Quick cheat sheet
    Command	                              First folder Python searches	                Result
    python -m test_mesh.runner tests/	        the folder I am in	               Works: the install makes test_mesh findable from anywhere
    
    python3.15 src/test_mesh/runner.py	          src/test_mesh/	               Works only if every import is test_mesh.… with no src.
    
    Old layout: python
    src/runner.py with from src.…	                   src/	                      Fails: src is not visible from inside itself
    
    Any import containing src.	              depends on where I stand	         Avoid: works by accident, can load a module twice