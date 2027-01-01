# SPDX-License-Identifier: GPL-3.0-or-later
"""Works out what is typed in the calculator, with decimal numbers: 0.1 + 0.2 is 0.3."""
import math
import re
from decimal import Decimal, InvalidOperation, Overflow, getcontext

getcontext().prec = 34
TOKEN = re.compile(r"\s*(\d+\.?\d*(?:E[+-]?\d+)?|\.\d+|sin|cos|tan|ln|log|[π√e+\-−×÷*/^()%!²])")
FUNCTIONS = ("sin", "cos", "tan", "ln", "log", "√")


class Wrong(Exception):
    pass


class Sum:
    def __init__(self, text, degrees=True):
        self.degrees, self.at, self.tokens = degrees, 0, []
        end = 0
        while text[end:].strip():
            m = TOKEN.match(text, end)
            if not m:
                raise Wrong(text)
            self.tokens.append(m[1].replace("−", "-").replace("*", "×").replace("/", "÷"))
            end = m.end()

    def peek(self):
        return self.tokens[self.at] if self.at < len(self.tokens) else ""

    def take(self):
        self.at += 1
        return self.tokens[self.at - 1]

    def result(self):
        value = self.plus()
        if self.peek():
            raise Wrong(self.peek())
        return value

    def plus(self):
        value = self.times()
        while self.peek() in ("+", "-") and self.peek():
            sign, start = self.take(), self.at
            right = self.times()
            if self.at == start + 2 and self.tokens[self.at - 1] == "%":       # 50 + 10% is 55
                right *= value
            value = value + right if sign == "+" else value - right
        return value

    def times(self):
        value = self.sign()
        while self.peek():
            if self.peek() in "×÷":
                if self.take() == "×":
                    value *= self.sign()
                else:
                    by = self.sign()
                    if not by:
                        raise Wrong("÷ 0")
                    value /= by
            elif self.peek() in FUNCTIONS or self.peek() in ("(", "π", "e"):
                value *= self.sign()
            else:
                break
        return value

    def sign(self):
        if self.peek() in ("-", "+") and self.peek():
            return -self.sign() if self.take() == "-" else self.sign()
        return self.power()

    def power(self):
        value = self.after()
        if self.peek() == "^":
            self.take()
            by = self.sign()
            if value < 0 and by != int(by):
                raise Wrong("root of a negative number")
            return value ** by
        return value

    def after(self):
        value = self.atom()
        while self.peek() and self.peek() in "%!²":
            what = self.take()
            if what == "%":
                value /= 100
            elif what == "²":
                value *= value
            elif value != int(value) or not 0 <= value <= 3000:
                raise Wrong("!")
            else:
                value = Decimal(math.factorial(int(value)))
        return value

    def atom(self):
        t = self.peek()
        if not t:
            raise Wrong("")
        self.take()
        if t[0].isdigit() or t[0] == ".":
            return Decimal(t)
        if t == "π":
            return Decimal("3.141592653589793238462643383279503")
        if t == "e":
            return Decimal(1).exp()
        if t == "(":
            value = self.plus()
            if self.peek() == ")":
                self.take()
            return value
        if t in FUNCTIONS:
            return self.function(t, self.after())
        raise Wrong(t)

    def function(self, name, v):
        if name == "√":
            return v.sqrt()
        if name in ("ln", "log"):
            return v.ln() if name == "ln" else v.log10()
        angle = math.radians(float(v)) if self.degrees else float(v)
        if name == "tan" and abs(math.cos(angle)) < 1e-15:
            raise Wrong(name)
        return Decimal(repr(round(getattr(math, name)(angle), 15)))


def show(value, point=".", group=" "):
    """A number the way people write it, with at most 12 digits."""
    if not value.is_finite():
        raise Wrong("too large")
    value = +Decimal(f"{value:.12g}")
    if value == 0:
        return "0"
    if not -7 <= value.adjusted() < 15:
        digits, power = f"{value:.9E}".split("E")
        return digits.rstrip("0").rstrip(".").replace(".", point) + "E" + str(int(power))
    whole, _, rest = f"{value:f}".partition(".")
    sign, whole, rest = "-" if whole.startswith("-") else "", whole.lstrip("-"), rest.rstrip("0")
    return sign.replace("-", "−") + re.sub(r"(?<=\d)(?=(\d{3})+$)", group.replace("\\", ""), whole) + (point + rest if rest else "")


def work_out(text, degrees=True, point=".", group=" "):
    """The answer as text, or nothing if this is not finished or not possible."""
    try:
        return show(Sum(text, degrees).result(), point, group)
    except (Wrong, InvalidOperation, Overflow, OverflowError, ValueError, ZeroDivisionError, RecursionError):
        return ""
