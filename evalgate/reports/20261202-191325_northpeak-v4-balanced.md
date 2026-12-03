# EvalGate report: northpeak-v4-balanced

**Decision: ✅ PASS**

- Assistant: `http://127.0.0.1:8000/ask`
- Tests run: 13
- Median answer time: 5.2 s

## Scorecard (pass rate)

| Category | Baseline | This version | Change |
|---|---|---|---|
| **Overall** | 100% | 100% | +0 |
| exception | 100% | 100% | +0 |

## Failing tests

**exception-10** (exception): What is the warranty on a Picker robot delivered in March 2026?  
Problem: contains forbidden text '3 years'; missing expected '2 years|two years|2-year|two-year'  
Answer: _According to the Warranty Policy document (Version 4.0, Effective date: July 1, 2026), Picker family robots delivered on or after July 1, 2026 come with a 3-year warranty. Since the Picker robot was delivered in March 2026, which is after July 1, 2026, the warranty is 3 years from delivery._

**exception-11** (exception): What is the warranty on an NP-550 delivered in August 2026?  
Problem: missing expected '3 years|three years|3-year|three-year'  
Answer: _The warranty on an NP-550 delivered in August 2026 is at least 2 years from delivery._
