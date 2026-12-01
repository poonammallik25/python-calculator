"""
Advanced Calculator
-------------------
A menu-driven calculator built with pure Python (no external libraries).

Features
  1. Basic mode        : + - * / // % **
  2. Scientific mode   : sqrt, factorial, log10, ln, sin, cos, tan, percentage
  3. Expression mode   : type a full expression like  2 + 3 * (4 - 1)
  4. Memory            : M+, M-, MR, MC
  5. History           : saved to history.json, view or clear anytime
  Extras: 'ans' = last answer, 'mem' = memory value, constants pi and e
"""

import ast
import json
import math
import operator
from datetime import datetime
from pathlib import Path

HISTORY_FILE = Path(__file__).with_name("history.json")

# ----------------------------------------------------------------------
# 1. Operators, functions and constants
# ----------------------------------------------------------------------
# Symbol -> function (used by Basic mode)
OPERATORS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "//": operator.floordiv,
    "%": operator.mod,
    "**": operator.pow,
}

# AST node type -> function (used by Expression mode)
AST_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
AST_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def factorial(x):
    """Factorial for whole numbers from 0 to 500."""
    if x != int(x) or x < 0:
        raise ValueError("Factorial needs a whole number that is 0 or more")
    if x > 500:
        raise ValueError("Number too large for factorial (max 500)")
    return math.factorial(int(x))


# Functions that take ONE number. Trigonometry works in degrees.
FUNCTIONS = {
    "sqrt": math.sqrt,
    "factorial": factorial,
    "log": math.log10,
    "ln": math.log,
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "abs": abs,
}

CONSTANTS = {"pi": math.pi, "e": math.e}

# Errors we expect and handle nicely
CALC_ERRORS = (ZeroDivisionError, ValueError, OverflowError, TypeError, SyntaxError)


# ----------------------------------------------------------------------
# 2. Helper functions
# ----------------------------------------------------------------------
def format_number(value):
    """Show 5.0 as 5 and long decimals with 10 significant digits."""
    if isinstance(value, int):
        return str(value)
    if value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    return f"{value:.10g}"


def check_real(value):
    """Python returns complex numbers for things like (-8) ** 0.5. Block that."""
    if isinstance(value, complex):
        raise ValueError("Result is not a real number")
    return value


def safe_eval(node, variables):
    """Walk the expression tree and calculate ONLY allowed operations.
    This is much safer than eval(), which can run any Python code."""
    if isinstance(node, ast.Expression):
        return safe_eval(node.body, variables)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise ValueError("Only numbers are allowed")

    if isinstance(node, ast.Name):
        if node.id in variables:
            return variables[node.id]
        raise ValueError(f"Unknown name: {node.id}")

    if isinstance(node, ast.BinOp) and type(node.op) in AST_OPERATORS:
        left = safe_eval(node.left, variables)
        right = safe_eval(node.right, variables)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Power is too large (max 1000)")
        return check_real(AST_OPERATORS[type(node.op)](left, right))

    if isinstance(node, ast.UnaryOp) and type(node.op) in AST_UNARY:
        return AST_UNARY[type(node.op)](safe_eval(node.operand, variables))

    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in FUNCTIONS
        and len(node.args) == 1
        and not node.keywords
    ):
        argument = safe_eval(node.args[0], variables)
        return check_real(FUNCTIONS[node.func.id](argument))

    raise ValueError("Unsupported expression")


def evaluate(expression, variables):
    tree = ast.parse(expression, mode="eval")
    return safe_eval(tree, variables)


def load_history():
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_history(history):
    try:
        HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")
    except OSError:
        print("Warning: could not save history.")


# ----------------------------------------------------------------------
# 3. The Calculator class (keeps memory, last answer and history)
# ----------------------------------------------------------------------
class Calculator:
    def __init__(self):
        self.memory = 0
        self.last_answer = 0
        self.history = load_history()

    # ---------- shared helpers ----------
    @property
    def variables(self):
        return {**CONSTANTS, "ans": self.last_answer, "mem": self.memory}

    def record(self, expression, result):
        """Show the result, remember it and save it to history."""
        self.last_answer = result
        text = format_number(result)
        print(f"  = {text}")
        self.history.append(
            {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "expression": expression,
                "result": text,
            }
        )
        save_history(self.history)

    def get_number(self, prompt):
        """Keep asking until the user gives a valid number, ans, mem, pi or e."""
        while True:
            raw = input(prompt).strip().lower()
            if raw in self.variables:
                return self.variables[raw]
            try:
                return float(raw)
            except ValueError:
                print("  Invalid number. Try again (you can also type ans, mem, pi, e).")

    # ---------- modes ----------
    def basic_mode(self):
        print("\n--- Basic Mode ---")
        symbol = input("Operator (+  -  *  /  //  %  **): ").strip()
        if symbol not in OPERATORS:
            print("  Unknown operator.")
            return
        a = self.get_number("First number : ")
        b = self.get_number("Second number: ")
        try:
            if symbol == "**" and abs(b) > 1000:
                raise ValueError("Power is too large (max 1000)")
            result = check_real(OPERATORS[symbol](a, b))
        except ZeroDivisionError:
            print("  Error: cannot divide by zero.")
            return
        except CALC_ERRORS as error:
            print(f"  Error: {error}")
            return
        self.record(f"{format_number(a)} {symbol} {format_number(b)}", result)

    def scientific_mode(self):
        print("\n--- Scientific Mode ---")
        print("1. Square root      2. Factorial     3. Log (base 10)")
        print("4. Natural log (ln) 5. Sine (deg)    6. Cosine (deg)")
        print("7. Tangent (deg)    8. Percentage    9. Absolute value")
        choice = input("Choose (1-9): ").strip()
        names = {
            "1": "sqrt", "2": "factorial", "3": "log", "4": "ln",
            "5": "sin", "6": "cos", "7": "tan", "9": "abs",
        }
        try:
            if choice in names:
                x = self.get_number("Enter number: ")
                name = names[choice]
                result = check_real(FUNCTIONS[name](x))
                self.record(f"{name}({format_number(x)})", result)
            elif choice == "8":
                percent = self.get_number("Percentage (e.g. 15): ")
                total = self.get_number("Of which number (e.g. 2000): ")
                result = percent / 100 * total
                self.record(f"{format_number(percent)}% of {format_number(total)}", result)
            else:
                print("  Invalid choice.")
        except CALC_ERRORS as error:
            print(f"  Error: {error}")

    def expression_mode(self):
        print("\n--- Expression Mode ---")
        print("Type any expression, e.g.  (2 + 3) * 4 ** 2 / 5")
        print("Functions: sqrt log ln sin cos tan abs factorial | Names: pi e ans mem")
        print("Type 'back' to return to the menu.")
        while True:
            expression = input("calc> ").strip()
            if expression.lower() in ("back", "exit", "q"):
                return
            if not expression:
                continue
            try:
                result = evaluate(expression, self.variables)
            except ZeroDivisionError:
                print("  Error: cannot divide by zero.")
            except CALC_ERRORS as error:
                print(f"  Error: {error}")
            else:
                self.record(expression, result)

    def memory_mode(self):
        print("\n--- Memory ---")
        print(f"Memory now: {format_number(self.memory)} | Last answer: {format_number(self.last_answer)}")
        print("1. M+ (add last answer)   2. M- (subtract last answer)")
        print("3. MR (recall)            4. MC (clear)")
        choice = input("Choose (1-4): ").strip()
        if choice == "1":
            self.memory += self.last_answer
            print(f"  Memory = {format_number(self.memory)}")
        elif choice == "2":
            self.memory -= self.last_answer
            print(f"  Memory = {format_number(self.memory)}")
        elif choice == "3":
            self.last_answer = self.memory
            print(f"  Memory value {format_number(self.memory)} is now 'ans'")
        elif choice == "4":
            self.memory = 0
            print("  Memory cleared.")
        else:
            print("  Invalid choice.")

    def history_mode(self):
        print("\n--- History ---")
        if not self.history:
            print("  No calculations yet.")
            return
        for item in self.history[-10:]:
            print(f"  [{item['time']}] {item['expression']} = {item['result']}")
        if input("Clear all history? (y/n): ").strip().lower() == "y":
            self.history.clear()
            save_history(self.history)
            print("  History cleared.")

    # ---------- main loop ----------
    def run(self):
        menu = {
            "1": self.basic_mode,
            "2": self.scientific_mode,
            "3": self.expression_mode,
            "4": self.memory_mode,
            "5": self.history_mode,
        }
        print("=" * 40)
        print("      ADVANCED PYTHON CALCULATOR")
        print("=" * 40)
        while True:
            print("\n1. Basic    2. Scientific    3. Expression")
            print("4. Memory   5. History       6. Exit")
            choice = input("Choose (1-6): ").strip()
            if choice == "6":
                print("Goodbye!")
                break
            action = menu.get(choice)
            if action:
                action()
            else:
                print("  Please choose a number from 1 to 6.")


if __name__ == "__main__":
    try:
        Calculator().run()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
