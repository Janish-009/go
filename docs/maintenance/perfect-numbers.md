# `perfect-numbers` Maintenance Notes

## Canonical Case Mapping (`exercises/practice/perfect-numbers/.meta/tests.toml`)

- **Total canonical cases:** 14
- **Before (included / excluded):** 14 included / 0 excluded
- **After (included / excluded):** 14 included / 0 excluded (no `include` flags changed)
- **Learner starter file:** Kept unsolved

| UUID | Canonical Description | Include Status | Go Reference (`Classify(n int64)`) Behavior |
| --- | --- | --- | --- |
| `163e8e86-7bfd-4ee2-bd68-d083dc3381a3` | Perfect numbers -> Smallest perfect number is classified correctly | Included | Tested against `Classify(n int64)` in `.meta/example.go`; proper divisors of `6` sum to `6` in `int64` and return `ClassificationPerfect`. |
| `169a7854-0431-4ae0-9815-c3b6d967436d` | Perfect numbers -> Medium perfect number is classified correctly | Included | Tested against `Classify(n int64)` in `.meta/example.go`; proper divisors of `28` sum to `28` in `int64` and return `ClassificationPerfect`. |
| `ee3627c4-7b36-4245-ba7c-8727d585f402` | Perfect numbers -> Large perfect number is classified correctly | Included | Tested against `Classify(n int64)` in `.meta/example.go`; loop over `i` from `1` to `n-1` accumulates proper divisors in `int64` within signed 64-bit bounds and returns `ClassificationPerfect`. |
