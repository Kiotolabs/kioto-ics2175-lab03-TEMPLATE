# ICS 2175 LAB 03 REPORT

## Introduction to Computer Programming – Weeks 5–9

**Student Name:** Clement Lesuuda
**Registration Number:** ENB211-0013/2025
**GitHub Username:** clementlesuuda0-byte
**Programme:** Agricultural and Biosystems Engineering
**Operating System:** Windows 11
**Development Environment:** Code::Blocks
**Compiler:** GCC

**Fork URL:** [https://github.com/clementlesuuda0-byte/kioto-ics2175-lab03]
**Pull Request URL:** [https://github.com/Kiotolabs/kioto-ics-lab03/pull/1]

---

## 1. Objective

The objective of Laboratory 03 was to develop and strengthen practical programming skills using the C programming language.

The laboratory covered programming concepts from Weeks 5 to 9, including variables, constants, data types, operators, expressions, selection statements, loops, nested loops, functions, scope and recursion.

Through the exercises, I practised writing, compiling, testing and debugging C programs. I also developed skills in tracing program execution and understanding how different programming statements affect the output.

## 2. Environment

The laboratory exercises were completed using the following development environment:

| Component            | Description                 |
| -------------------- | --------------------------- |
| Operating system     | Windows 11                  |
| IDE                  | Code::Blocks                |
| Compiler             | GCC                         |
| Programming language | C                           |
| Compiler version     | [Insert actual GCC version] |
| Code::Blocks version | [Insert actual version]     |

Code::Blocks was used to write and manage the C source files, while GCC was used to compile the programs.

The programs were tested using sample inputs to check whether their outputs matched the expected results.

## 3. One Bug Encountered Per Week (Weeks 5–9)

The following section should describe the actual errors encountered while completing the exercises. The examples below are possible issues to check against my experience.

### Week 5 – Variables, Constants and Data Types

**Possible issue:** Incorrect calculation of an average due to integer division.

**What I observed:** The program returned 23 instead of 23.75 when calculating 95 divided by 4.

**Why it happened:** Both operands were integers, so C performed integer division and discarded the fractional part.

**How it was fixed:** I used type casting to convert the numerator into a double before division.

### Week 6 – Operators and Expressions

**Possible issue:** Incorrect calculation caused by misunderstanding operator precedence.

**What I observed:** The calculated result did not match the expected mathematical result.

**Why it happened:** I did not initially account for the order in which multiplication, division and other operators are evaluated.

**How it was fixed:** I reviewed operator precedence and used parentheses where necessary to make calculations clearer.

### Week 7 – Selection Statements

**Possible issue:** Incorrect classification due to the order of conditions in an if/else-if statement.

**What I observed:** A moisture value could be assigned to the wrong classification.

**Why it happened:** The conditions were not arranged carefully according to the moisture thresholds.

**How it was fixed:** I arranged the conditions from the lowest threshold to the highest and tested values around the boundaries.

### Week 8 – Loops and Nested Loops

**Possible issue:** Incorrect loop termination or grid total.

**What I observed:** The program could produce an incorrect number of repetitions or an incorrect sum.

**Why it happened:** Loop boundaries or the position of the sum calculation were incorrect.

**How it was fixed:** I checked the loop conditions, ensured that the inner loop handled columns and the outer loop handled rows, and updated the total for each cell.

### Week 9 – Functions, Scope and Recursion

**Possible issue:** Function declaration or definition not matching the supplied header file.

**What I observed:** The compiler could report a conflicting function declaration or an incompatible return type.

**Why it happened:** The function implementation did not match the required function signature.

**How it was fixed:** I checked the supplied `functions.h` file and ensured that each function used the correct name, parameters and return type.

## 4. Two Tracing Questions: Manual Working

### Question 1 – Compound Assignment

Given:

```c
int x = 4;

x += 6;
x *= 2;
x -= x % 4;
```

**Step 1: Initial value**

[
x=4
]

**Step 2: First compound assignment**

[
x=x+6=4+6=10
]

**Step 3: Second compound assignment**

[
x=x\times2=10\times2=20
]

**Step 4: Calculate the remainder**

[
20%4=0
]

Therefore:

[
x=20-0=20
]

**Final answer:**

[
\boxed{x=20}
]

### Question 2 – Operator Precedence

Given:

```c
r = 18 + 6 * 5 % 5 - 41 / 4;
```

**Step 1: Multiplication**

[
6\times5=30
]

**Step 2: Modulus**

[
30%5=0
]

**Step 3: Integer division**

[
41/4=10
]

**Step 4: Substitute the results**

[
r=18+0-10
]

[
r=8
]

**Final answer:**

[
\boxed{r=8}
]

These questions helped me understand compound assignment, integer arithmetic, modulus and operator precedence.

## 5. Reflection

The laboratory helped me improve my understanding of C programming through practical exercises.

One of the challenging areas was understanding the difference between integer division and floating-point division. I also needed to pay attention to loop conditions, nested loops and the order of execution of expressions.

Working through the exercises improved my ability to identify programming errors and understand how to correct them. The tracing questions also helped me develop a systematic approach to following program execution by hand.

If I were to complete the laboratory again, I would test each program using several different inputs, including boundary values and invalid inputs. I would also pay closer attention to the starter files and function declarations before writing the implementation.

Overall, Laboratory 03 strengthened my programming skills and increased my confidence in writing, compiling, testing and debugging C programs.

---

