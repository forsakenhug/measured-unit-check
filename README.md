# Measured Unit Check

A dependency-free check for a known slice of code that must be measured by cdd-lint. A report can say `PASS` with `units=0` when the parser skipped the only source file. This guard treats a below-baseline count or a warning as a failure, even when cdd itself exits zero.

```sh
cdd check --all --format console > cdd.log 2>&1 && \
  python measured_unit_check.py cdd.log --min-units 1
```

Use a positive floor measured on the **same** scope and configuration; 1 is appropriate for a single fixture that should result in one unit. Save a single UTF-8 console report without color codes and include stderr so warnings cannot disappear. Review benign warnings in cdd before using this strict gate on a noisy project. Exit codes: 0 accepted; 1 failed policy; 2 missing/invalid input.

This is not a parser fix. A count floor is not a file-by-file inventory. It does not prove that every file was analyzed, and it does not run cdd or rewrite source code.

The unit-coverage regression is exercised with saved console examples for the measured control and a skipped-source result, plus seven CLI cases. Validate with `python -m unittest -v`.
