# Tutorial: Build an Advanced Calculator in Python (step by step)

Goal: learn **logic, loops, functions, error handling, classes and file handling** by building one project.
Time: about 2 to 3 hours if you type the code yourself. Do NOT copy-paste at first. Type it. That is how you learn.

---

## Step 0: Setup (10 minutes)

1. Install Python 3.10+ from python.org (tick "Add Python to PATH").
2. Install VS Code.
3. Create a folder `python-calculator` and inside it a file `calculator.py`.
4. Check: open terminal in that folder and run `python --version`.

---

## Step 1: A tiny calculator (learn: input, if/elif, float)

```python
a = float(input("First number: "))
op = input("Operator (+ - * /): ")
b = float(input("Second number: "))

if op == "+":
    print(a + b)
elif op == "-":
    print(a - b)
elif op == "*":
    print(a * b)
elif op == "/":
    print(a / b)
else:
    print("Unknown operator")
```

**Learn:**
- `input()` always returns text (string). `float()` converts it to a number.
- `if / elif / else` chooses what to run.

**Try to break it:** type `abc` as a number, or divide by 0. It crashes. Fixing crashes is the next steps.

---

## Step 2: Handle errors (learn: try / except)

```python
try:
    a = float(input("First number: "))
    b = float(input("Second number: "))
    print(a / b)
except ValueError:
    print("Please enter a valid number")
except ZeroDivisionError:
    print("Cannot divide by zero")
```

**Learn:** `try` runs risky code. If an error happens, the matching `except` runs instead of crashing.
Common errors: `ValueError` (bad conversion), `ZeroDivisionError`, `OverflowError`, `TypeError`.

---

## Step 3: Keep asking until input is valid (learn: while loop, functions)

```python
def get_number(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Invalid number. Try again.")
```

**Learn:**
- A function (`def`) is a reusable block. Write once, use many times.
- `while True` repeats forever until `return` or `break`.

---

## Step 4: Use a dictionary instead of many if/elif (learn: dictionaries, operator module)

```python
import operator

OPERATORS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "//": operator.floordiv,   # floor division: 7 // 2 = 3
    "%": operator.mod,         # remainder:      7 % 2 = 1
    "**": operator.pow,        # power:          2 ** 3 = 8
}

symbol = input("Operator: ")
if symbol in OPERATORS:
    print(OPERATORS[symbol](10, 3))
```

**Learn:** a dictionary maps a key to a value. Here, a symbol maps to a *function*.
Functions can be stored in variables and dictionaries. This is a very important Python idea.
Adding a new operator now needs only one new line.

---

## Step 5: Main menu loop (learn: program structure)

```python
while True:
    print("1. Basic  2. Scientific  3. Exit")
    choice = input("Choose: ")
    if choice == "3":
        print("Goodbye!")
        break
    elif choice == "1":
        basic_mode()
    elif choice == "2":
        scientific_mode()
    else:
        print("Invalid choice")
```

**Learn:** `break` exits the loop. Every real program is "show menu, take choice, do task, repeat".

---

## Step 6: Scientific functions (learn: math module, lambda)

```python
import math

print(math.sqrt(16))        # 4.0
print(math.log10(1000))     # 3.0
print(math.log(math.e))     # 1.0  (natural log, ln)
print(math.factorial(5))    # 120
print(math.sin(math.radians(30)))   # 0.5 (approximately)
```

**Important:** `math.sin()` expects **radians**. Users think in **degrees**, so convert with `math.radians()`.

A `lambda` is a one-line function:
```python
sin_deg = lambda x: math.sin(math.radians(x))
```

Put all one-input functions in a dictionary:
```python
FUNCTIONS = {"sqrt": math.sqrt, "sin": sin_deg, "log": math.log10}
```

Edge cases to handle (that is what makes it "advanced"):
- `sqrt(-1)` raises `ValueError`
- `factorial(2.5)` and `factorial(-3)` are invalid
- `factorial(100000)` would freeze the computer, so we set a limit of 500

---

## Step 7: Expression mode safely (learn: ast, recursion)

Users love typing `(2 + 3) * 4`. The easy way is `eval()`, but **never use eval on user input**.
Someone could type `__import__("os").system("...")` and run dangerous commands.

Safe way: parse the text into a tree with the `ast` module and calculate only what you allow.

```python
import ast

tree = ast.parse("2 + 3 * 4", mode="eval")
print(ast.dump(tree))   # run this to SEE the tree
```

The tree for `2 + 3 * 4` looks like:
```
      +
     / \
    2   *
       / \
      3   4
```
The `*` is deeper, so it is calculated first. That is how operator precedence works.

Our `safe_eval` function walks this tree using **recursion** (a function calling itself):
- Node is a number? return it.
- Node is `+ - * /` with left and right? calculate left, calculate right (recursion), then apply the operator.
- Node is a function call like `sqrt(...)` and the name is in our allowed list? calculate it.
- Anything else? raise an error.

**Challenge:** run `ast.dump()` on `sqrt(16) + 2` and draw the tree on paper.

---

## Step 8: Memory and last answer (learn: classes)

A class keeps related data and functions together:

```python
class Calculator:
    def __init__(self):          # runs when you create the object
        self.memory = 0
        self.last_answer = 0

    def record(self, result):
        self.last_answer = result

calc = Calculator()
calc.record(42)
print(calc.last_answer)   # 42
```

**Learn:**
- `self` means "this calculator object".
- `__init__` is the setup method.
- Why a class here? Memory, last answer and history are shared by all modes. One object holds them all.

---

## Step 9: Save history to a file (learn: JSON, file handling)

```python
import json
from pathlib import Path

HISTORY_FILE = Path("history.json")

def save_history(history):
    HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")

def load_history():
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []
```

**Learn:** JSON stores lists and dictionaries as text. `try/except` handles the first run, when the file does not exist yet.

---

## Step 10: Put it all together

The full, working project is in `calculator.py`. Read it top to bottom in this order:
1. Imports and constants
2. Helper functions (`format_number`, `check_real`, `safe_eval`, history functions)
3. The `Calculator` class (modes)
4. The `if __name__ == "__main__":` block at the bottom (starts the program)

`if __name__ == "__main__":` means "run this only when I run this file directly, not when another file imports it".

---

## Step 11: Test like a developer

Try each of these and check the output:

| Input | Expected |
|-------|----------|
| `10 / 0` | Error: cannot divide by zero |
| `(-8) ** 0.5` | Error: Result is not a real number |
| `factorial(5)` | 120 |
| `sin(30)` | 0.5 |
| `2 ** 5000` | Error: Power is too large |
| `__import__("os")` | Error: Unsupported expression |
| `sqrt(ans)` after getting 16 | 4 |
| `15% of 2000` (Scientific, option 8) | 300 |

Writing down test cases like this is a habit recruiters like.

---

## Step 12: Practice challenges (do these yourself)

1. **Easy:** add `cbrt` (cube root) to `FUNCTIONS`.
2. **Easy:** show the last 5 history items instead of 10.
3. **Medium:** add a `mode` that converts temperature (C, F, K).
4. **Medium:** support `round(x)` in expression mode.
5. **Hard:** add `pytest` tests for `evaluate()`.
6. **Hard:** build a Tkinter GUI on top of `evaluate()`.

---

## Step 13: Publish on GitHub

```bash
git init
git add .
git commit -m "Add advanced calculator with scientific and expression modes"
git branch -M main
git remote add origin https://github.com/poonammallik25/python-calculator.git
git push -u origin main
```

Before pushing:
1. Create an empty repo named `python-calculator` on github.com (no README, since we have one).
2. Add a `.gitignore` file containing `history.json` and `__pycache__/` so personal history is not uploaded.
3. Add a screenshot of the terminal to the README.
4. Add repo topics: `python`, `calculator`, `cli`, `beginner-project`.

---

## Key concepts you learned

| Concept | Where used |
|---------|-----------|
| Variables, input, types | Step 1 |
| Conditions | Step 1 |
| Exceptions | Steps 2, 6 |
| Loops | Steps 3, 5 |
| Functions and lambda | Steps 3, 6 |
| Dictionaries | Steps 4, 6 |
| Modules (math, operator, json) | Steps 4, 6, 9 |
| Recursion and ast | Step 7 |
| Classes and objects | Step 8 |
| File handling | Step 9 |
| Git and GitHub | Step 13 |
