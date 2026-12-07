# Combine tests: combine/a+b

Result: FAIL

## Commands

- `python3 tests/test_discount.py` — exit 1 — origin: feature a — log: `.harness/evidence/combine-tests/01-tests-test-discount-py.log`
- `python3 tests/test_prices.py` — exit 0 — origin: feature b — log: `.harness/evidence/combine-tests/02-tests-test-prices-py.log`
- `python3 tests/test_tax.py` — exit 0 — origin: feature b — log: `.harness/evidence/combine-tests/03-tests-test-tax-py.log`
- `python3 -m compileall -q shop` — exit 0 — origin: build check — log: `.harness/evidence/combine-tests/04-build-check.log`
- type check: not configured
