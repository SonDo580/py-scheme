from __future__ import annotations
import math
import operator as op
from typing import Iterable, Union, Any
import readline  # provides arrow-key navigation and history for REPL
import sys

# ===== Scheme Types =====
Symbol = str
Number = int | float
Atom = Symbol | Number
List = list
Exp = Union[Atom, List, "Procedure", Any]


# ===== Tokenizing/Lexing =====
def tokenize(program: str) -> list[str]:
    """Convert a string of characters into a list of tokens."""
    lines: list[str] = []
    for line in program.splitlines():
        # handle comment: strip everything after the first ';'
        line = line.split(";")[0]
        lines.append(line)

    # rejoin lines, pad parentheses, and split to tokens
    return " ".join(lines).replace("(", " ( ").replace(")", " ) ").split()


# ===== Parsing =====
def parse(program: str) -> Exp:
    """Read a Scheme expression from a string."""
    tokens = tokenize(program)
    return read_from_tokens(tokens)


def read_from_tokens(tokens: list[str]) -> Exp:
    """Read an expression from a sequence of tokens."""
    if len(tokens) == 0:
        raise SyntaxError("unexpected EOF.")

    token = tokens.pop(0)
    if token == "(":
        L: List = []
        while tokens[0] != ")":
            L.append(read_from_tokens(tokens))
        tokens.pop(0)  # pop off ')'
        return L
    elif token == ")":
        raise SyntaxError("unexpected )")
    else:
        return atom(token)


def atom(token: str) -> Exp:
    """Numbers become numbers; every other token is a symbol."""
    try:
        return int(token)
    except ValueError:
        try:
            return float(token)
        except ValueError:
            return Symbol(token)


# ===== Environment =====
class Env(dict):
    """Map variables to values. Point to an enclosing environment."""

    def __init__(
        self,
        params: Iterable[Symbol] = (),
        args: Iterable[Exp] = (),
        outer: Env | None = None,
    ):
        self.update(zip(params, args))
        self.outer = outer

    def find(self, var: Symbol) -> Env:
        """Find the innermost Env where var appears"""
        if var in self:
            return self
        if self.outer is None:
            raise NameError(f"'{var}' is not defined")
        return self.outer.find(var)


def standard_env() -> Env:
    """An environment with Scheme standard procedures."""
    env = Env()
    env.update(vars(math))  # sin, cos, sqrt, pow, pi, e, ...
    env.update(
        {
            "+": op.add,
            "-": op.sub,
            "*": op.mul,
            "/": op.truediv,
            ">": op.gt,
            "<": op.lt,
            ">=": op.ge,
            "<=": op.le,
            "=": op.eq,
            "abs": abs,
            "append": op.add,
            "apply": lambda proc, args: proc(*args),
            "begin": lambda *x: x[-1],
            "car": lambda x: x[0],
            "cdr": lambda x: x[1:],
            "cons": lambda x, y: [x] + y,
            "eq?": op.is_,
            "expt": pow,
            "equal?": op.eq,
            "length": len,
            "list": lambda *x: List(x),
            "list?": lambda x: isinstance(x, List),
            "map": map,
            "max": max,
            "min": min,
            "not": op.not_,
            "null?": lambda x: x == [],
            "number?": lambda x: isinstance(x, Number),
            "print": scheme_print,
            "procedure?": callable,
            "round": round,
            "symbol?": lambda x: isinstance(x, Symbol),
        }
    )
    return env


# ===== Procedure =====
class Procedure(object):
    """A user-defined Scheme procedure."""

    def __init__(self, params: List[Symbol], body: Exp, env: Env):
        self.params, self.body, self.env = params, body, env

    def __call__(self, *args):
        # don't support variadic arguments
        if len(args) != len(self.params):
            raise TypeError(f"expected {len(self.params)} arguments, got {len(args)}")

        return eval(self.body, Env(self.params, args, outer=self.env))


# ===== Evaluation =====
def eval(x: Exp, env: Env) -> Exp | None:
    """Evaluate an expression in an environment."""
    # Scheme atom
    if isinstance(x, Symbol):
        # variable reference
        return env.find(x)[x]

    elif not isinstance(x, List):
        # constant literal
        return x

    # Scheme list (special forms & procedure call)
    op, *args = x
    if op == "quote":
        # quotation
        if len(args) != 1:
            raise SyntaxError(f"quote: expected 1 argument, got {len(args)}")
        return args[0]  # don't evaluate

    elif op == "if":
        # conditional
        if len(args) not in [2, 3]:
            raise SyntaxError(f"if: expected 2 or 3 arguments, got {len(args)}")

        test = args[0]
        conseq = args[1]
        alt = args[2] if len(args) == 3 else None

        exp = conseq if eval(test, env) else alt
        return eval(exp, env) if exp is not None else None

    elif op == "define":
        # only support 1-expression body
        if len(args) != 2:
            raise SyntaxError(f"define: expected 2 arguments, got {len(args)}")

        # don't support (define (f arg...) body...)
        if not isinstance(args[0], Symbol):
            raise SyntaxError("define: first argument must be symbol")

        symbol, exp = args
        env[symbol] = eval(exp, env)  # always add to the innermost Env
        return None

    elif op == "set!":
        # assignment
        if len(args) != 2:
            raise SyntaxError(f"set!: expected 2 arguments, got {len(args)}")

        if not isinstance(args[0], Symbol):
            raise SyntaxError("set!: first argument must be symbol")

        symbol, exp = args
        env.find(symbol)[symbol] = eval(exp, env)
        return None

    elif op == "lambda":
        # user-defined procedure
        # only support 1-expression body
        if len(args) != 2:
            raise SyntaxError(
                f"lambda: expected 2 arguments (params and body), got {len(args)}"
            )

        params, body = args
        if not isinstance(params, List) or not all(
            isinstance(p, Symbol) for p in params
        ):
            raise SyntaxError("lambda: first argument must be a list of symbols")

        return Procedure(params, body, env)

    else:
        # procedure call
        proc = eval(op, env)
        if not callable(proc):
            raise TypeError(f"'{scheme_str(proc)}' is not a procedure")

        vals = [eval(arg, env) for arg in args]
        return proc(*vals)


# ===== User-interaction =====
def repl(prompt: str, global_env: Env) -> None:
    """A prompt-read-eval-print loop."""
    while True:
        try:
            line = input(prompt)
            if not line.strip():
                continue

            val = eval(parse(line), global_env)
            scheme_print(val)
        except (EOFError, KeyboardInterrupt):
            # Handle Ctrl+D and Ctrl+C gracefully
            print("\nExiting.")
            break
        except Exception as e:
            print(f"Error: {e}")


# ===== Load file =====
def load(filename: str, global_env: Env):
    """Read a Scheme source file and evaluate all expressions in it."""
    try:
        with open(filename, "r") as f:
            tokens = tokenize(f.read())
            while tokens:
                # Parse and evaluate 1 full expression at a time
                exp = read_from_tokens(tokens)
                eval(exp, global_env)
    except OSError as e:
        print(f"I/O error with '{filename}': {e.strerror}")


# ===== Utils =====
def scheme_print(val: Exp | None = None) -> None:
    if val is not None:
        print(scheme_str(val))
    else:
        print()


def scheme_str(exp: Exp) -> str:
    """Convert Python object to Scheme-readable string."""
    if isinstance(exp, List):
        return f"({' '.join(map(scheme_str, exp))})"
    return str(exp)


if __name__ == "__main__":
    global_env = standard_env()
    if len(sys.argv) == 1:
        repl("scheme.py> ", global_env)
    elif len(sys.argv) == 2:
        global_env = standard_env()
        load(sys.argv[1], global_env)
    else:
        print("Usage: python scheme.py [<filename>]")
