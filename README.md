## Description

An interpreter for most of the Scheme dialect of Lisp, built with Python.

## Guide

https://norvig.com/lispy.html

## Usage

```bash
# REPL mode
python scheme.py

# Load file
python scheme.py <filename>
```

## Example Scheme file

See `example.scm`

## Self-extension

- variable resolution: raise if not found.
- validation for special forms: argument counting and type checking.
- REPL enhancement: history navigation, error printing.
- comments.
- load file.
- `if`: optional _else_ branch.
