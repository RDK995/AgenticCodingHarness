# Combine: a+b

Branch: `combine/a+b`
Base: 773281c4d2867e49fc65aa322e140ff4072090f2 (main checkout HEAD when the combine started)
Order: a, b

## Merges

- `feature/a` — merged 20fcd211d7783bdc0d2adc434756912298b9dc49
- `feature/b` — merged 1fb24b07401c41b23bd32a75504be1f107fd1e8a

## Conflicts

- `shop/methods.py` (merging `feature/b`) — ours: feature a added "card" to METHODS; theirs: feature b added "voucher" to METHODS; resolved: kept both entries (cash, card, voucher); both features acceptance criteria still hold; decided by: skill
- `shop/fees.py` (merging `feature/b`) — ours: feature a: fee() returns amount * 2 // 100 (2% card fee, AC1 fee(100)==2); theirs: feature b: fee() returns amount * 5 // 100 (5% voucher fee, AC2 fee(100)==5); resolved: owner chose option 1: kept feature a (2%); feature b fee test (tests/test_b.py test_fee) now fails, left in place and not weakened; per-method fee is a follow-up; decided by: owner
