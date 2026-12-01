# 🧮 Advanced Python Calculator

A menu-driven command-line calculator built with **pure Python** (no external libraries).
Project 1 of my **8 Python Projects** series.

## ✨ Features

| Mode | What it does |
|------|--------------|
| **Basic** | `+  -  *  /  //  %  **` with input validation |
| **Scientific** | square root, factorial, log10, ln, sin, cos, tan (degrees), percentage, absolute value |
| **Expression** | type full expressions like `(2 + 3) * 4 ** 2 / 5` |
| **Memory** | M+, M-, MR, MC |
| **History** | every calculation saved to `history.json`; view or clear anytime |

Extras: `ans` (last answer), `mem` (memory value), constants `pi` and `e`.

## 🔒 Safe by design
Expression mode does **not** use `eval()`. It reads the expression with Python's `ast` module and
allows only numbers, math operators and a fixed list of functions, so malicious input cannot run code.

## 🚀 How to run

```bash
git clone https://github.com/poonammallik25/python-calculator.git
cd python-calculator
python calculator.py
```
Requires Python 3.8+. No installation of packages needed.

## 📸 Example
![Calculator demo](screenshots/demo.png)
```
calc> (2 + 3) * 4 ** 2 / 5
  = 16
calc> sqrt(ans)
  = 4
calc> 10 / 0
  Error: cannot divide by zero.
```

## 🧠 Concepts used
Functions · loops · `while True` menus · dictionaries · classes and objects · exception handling ·
JSON file handling · `ast` module · input validation

## 🔮 Future ideas
- GUI version with Tkinter
- Unit converter (length, weight, temperature)
- Unit tests with `pytest`

## 👩‍💻 Author
**Poonam Mallik** · [LinkedIn](https://linkedin.com/in/poonammallik-648aba413) · [GitHub](https://github.com/poonammallik25)
