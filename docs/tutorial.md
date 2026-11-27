# Membrane Computing (Malta) Tutorial

This tutorial provides a hands-on introduction to membrane computing (P-systems) using the `malta` package. All code blocks in this document are executable interactive doctests.

---

## 1. Core Concepts

A membrane system (P-system) consists of:
- **Regions (Membranes)**: Hierarchically nested compartments delimited by membranes, with an outermost membrane termed the *skin*.
- **Multisets of Objects**: Symbols (represented as token strings and counts) residing inside specific regions.
- **Evolution Rules**: Rewriting rules that consume objects and produce new objects, optionally transferring them across parent/child membranes.
- **Maximal Parallelism**: In each discrete clock tick, all applicable rules consume as many reactants as possible simultaneously.

---

## 2. Membrane Definition

Regions are defined using `malta.psystem.Region` and wrapped in a `malta.psystem.System`. Initial contents are specified as multisets (`collections.Counter`).

```python
>>> from collections import Counter
>>> from malta.psystem import Region, Rule, Status, System, run

>>> # Define a skin membrane containing 3 'a' particles and an evolution rule
>>> rule1 = Rule(Counter({"a": 1}), [("b", "here"), ("b", "here")])
>>> skin = Region("0", Counter({"a": 3}), [rule1])
>>> system = System(skin)
>>> system.skin.name
'0'
>>> system.skin.contents["a"]
3

```

Membranes can also be hierarchically nested:

```python
>>> inner = Region("inner", Counter({"x": 2}), [])
>>> outer = Region("skin", Counter({"y": 1}), [], children=[inner])
>>> nested_system = System(outer)
>>> len(nested_system.skin.children)
1
>>> nested_system.skin.children[0].name
'inner'

```

---

## 3. Rule Execution and Maximal Parallelism

Under maximal parallelism, each clock tick applies rules concurrently until no more reactants can be consumed.

In this example, the rule `a -> b b` consumes 1 `a` and produces 2 `b`s. With 3 `a`s initially present, 3 rule applications execute in step 1, leaving 0 `a`s and 6 `b`s:

```python
>>> result = run(system, seed=0, max_steps=10)
>>> result.status == Status.HALTED
True
>>> result.steps
1
>>> result.final["0"]["b"]
6
>>> result.final["0"].get("a", 0)
0

```

---

## 4. Catalyst Bindings and Threshold Decisions

### Catalysts

Catalysts are auxiliary objects required for a reaction to proceed, but they are not consumed or modified during the reaction:

```python
>>> # Rule: a -> b catalyzed by c (c is preserved)
>>> cat_rule = Rule(
...     Counter({"a": 1}),
...     [("b", "here")],
...     catalyst=Counter({"c": 1}),
... )
>>> cat_skin = Region("0", Counter({"c": 1, "a": 3}), [cat_rule])
>>> cat_result = run(System(cat_skin), seed=0, max_steps=10)
>>> cat_result.status == Status.HALTED
True
>>> cat_result.final["0"]["c"]
1
>>> cat_result.final["0"]["b"]
3
>>> cat_result.final["0"].get("a", 0)
0

```

### Threshold Decisions

The `malta.psystem.threshold` module implements deterministic counting-threshold decisions: deciding whether the count of an input symbol `n` meets or exceeds a threshold `k` ($n \ge k$):

```python
>>> from malta.psystem.threshold import decide, counting_threshold, YES

>>> # Case 1: 3 'a' particles with threshold k=2 (3 >= 2 -> True)
>>> yes_1, result_1 = decide("a", k=2, n=3)
>>> yes_1
True
>>> result_1.final["0"].get(YES)
1

>>> # Case 2: 1 'a' particle with threshold k=2 (1 >= 2 -> False)
>>> yes_2, result_2 = decide("a", k=2, n=1)
>>> yes_2
False
>>> result_2.final["0"].get(YES, 0)
0

```

---

## 5. CEC2017 Benchmark Evaluation

Malta includes benchmark suites for evaluating optimization algorithms on standardized benchmark problems, such as the IEEE CEC2017 benchmark suite.

### Accessing CEC2017 Functions

The `benchmarks.suites.cec2017.CEC2017Suite` provides access to shifted and rotated test functions across multiple dimensions (10D, 30D, 50D, 100D):

```python
>>> import numpy as np
>>> from benchmarks.suites.cec2017 import CEC2017Suite

>>> suite = CEC2017Suite()
>>> suite.name
'CEC2017'
>>> 10 in suite.supported_dimensions
True

>>> # Inspect Function 1 (Shifted and Rotated Bent Cigar Function)
>>> f1 = suite.get_function(func_id=1, dimension=10)
>>> f1.name
'F1: Shifted and Rotated Bent Cigar Function'
>>> f1.dimension
10
>>> f1.optimum_value
100.0

>>> # Evaluate function at candidate coordinate vector
>>> x = np.zeros(10)
>>> val = f1(x)
>>> isinstance(val, float)
True
>>> round(val, 1)
100.0

```

### Evaluating Custom Candidate Solutions

Any search candidate in $[-100, 100]^D$ can be evaluated directly:

```python
>>> candidate = np.array([10.0] * 10)
>>> score = f1(candidate)
>>> score >= f1.optimum_value
True

```
