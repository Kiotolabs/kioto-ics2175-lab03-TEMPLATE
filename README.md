# ICS 2175 - Laboratory 03 (Weeks 5-9 consolidation)

Kioto iLMs · Introduction to Computer Programming. Read the Lab 03 tutorial handout first.

## What to do
1. Fork this repo, clone your fork, create branch `student/<REG>/lab03` (same style as Lab 02).
2. Edit `student.json` (name, registration number, **your GitHub username**).
3. Generate your personal constants: use the generator in the tutorial, or run `python tools/grader.py spec --github YOUR-USERNAME` (writes `MY_TASKS.md`).
4. Complete every TODO in `src/` (eight C files). Replace the header placeholders (`Name:` and `Reg:`) in each file.
5. Answer the five tracing questions in `answers.json`.
6. Commit at least 3 times, push, open a pull request to `Kiotolabs/main`.
7. Read the **Checks** tab on your PR: the summary shows marks and which tests fail.

## Do not edit
`tests/`, `tools/`, `include/functions.h`, `.github/`. The lecturer's trusted run uses its own copies and flags changes.

## Build one file in Code::Blocks or a terminal
`gcc -std=c11 -Wall -Wextra src/w5_conversion.c -o w5 -lm` then run `w5` and type the inputs.
Programs must read from `stdin` and print the exact `Label: value` lines named in each file's comment.
