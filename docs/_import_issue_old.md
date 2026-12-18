# Why Python Imports Break (And How to Fix Them) - > python3.15 src/runner.py

Whenever Python sees a line like `from src.fixtures import fixture`, it doesn't search your entire computer. Instead, it checks a short list of approved folders called **`sys.path`** (think of it as Python's **Approved Search Folders** list).

If the `src` folder isn't visible inside one of those approved folders, Python stops and throws:
`ModuleNotFoundError: No module named 'src'`

---

## ❌ Why `python3.15 src/runner.py` Fails Initially

When you hand Python a direct file path (with slashes `/` and `.py`), Python looks at **where that specific file sits** and puts *that folder* at the top of its Approved Search Folders list.

* **Folder added to search list:** `.../sandbox_V2/src/`
* **What Python does:** It stands inside the `src/` folder and looks around for a folder called `src` (so it can open `src/fixtures.py`).
* **Why it fails:** Since Python is *already* standing inside `src/`, it can't see a folder named `src` inside itself (`src/src/` doesn't exist). It panics and crashes.

---

## Fix 1: Running With `-m` (`python3.15 -m src.runner`)

The `-m` stands for **Module**. Instead of pointing to a file on your hard drive, you are telling Python: *"Stand right here in my current terminal folder (`sandbox_V2`) and look up the `src.runner` module."*

* **Folder added to search list:** `.../sandbox_V2/` (your main project root)
* **What Python does:** It stands in `sandbox_V2/`, looks around, and immediately sees the `src/` folder right in front of it.
* **Why it works:** `from src.fixtures import fixture` works cleanly because `src` is visible from where Python is standing.
* **The only catch:** You have to remember to type `-m` (without `.py`) and always run it from your main project root folder.

---

## Fix 2: `pyproject.toml` + `pip install -e .` (The Permanent Shortcut)

If you don't want to worry about `-m` flags or which folder your terminal is currently in, you can register your project directly into your virtual environment (`.venv`).

1. **`pyproject.toml` (The ID Card):** You place this file in your main project folder (`sandbox_V2/`). It simply tells Python: *"Hello, this folder is an official Python project containing `src` and `tests`."*
2. **`pip install -e .` (Saving the Address):** You run this command once inside your active virtual environment.
   * The `.` means "this current folder."
   * The `-e` means **Editable** (it creates a live shortcut link to your code rather than copying it, so any edits you make to `runner.py` take effect immediately without reinstalling).

* **What happens under the hood:** Your virtual environment permanently adds `.../sandbox_V2/` to Python's global Approved Search Folders list.
* **Why it works everywhere:** Now, whether you run `python3.15 src/runner.py` or `python3.15 -m src.runner`—even from a completely different folder—Python always knows where `src` lives.

---

## 📋 Quick Cheat Sheet

| Method | Where Python Looks | Pros & Cons |
| :--- | :--- | :--- |
| **`python3.15 src/runner.py`** (No setup) | Inside `src/` | **Fails** because it can't see `src` from inside `src`. |
| **`python3.15 -m src.runner`** | Inside `sandbox_V2/` | **Works** with zero config; just remember `-m` and run from root. |
| **`pyproject.toml` + `pip install -e .`** | `sandbox_V2/` (Permanently saved) | **Works everywhere** with any command (`src/runner.py` or `-m`). |
