# Month-end order and refund reconciliation

Build a Python 3.12 standard-library CLI. Run `python main.py INPUT_DIRECTORY`. Read the four CSVs below and print exactly one JSON object. Use integer minor units throughout. Input dates are valid ISO YYYY-MM-DD. All input headers are present. Data can contain thousands of unordered rows. Do not require network access.

Inputs:

- settings.csv: as_of (a single row). Include events on that date.
- orders.csv: order_id,currency,expected_minor. Order IDs are unique. Orders are prevalidated and expected amounts nonnegative.
- payments.csv: event_id,order_id,currency,date,status,amount_minor. Only CAPTURED events affect totals; AUTHORIZED and VOID are ignored.
- refunds.csv: event_id,order_id,currency,date,status,amount_minor. Only SETTLED events affect totals; REQUESTED and REJECTED are ignored.

Apply these rules to payments and refunds independently. Ignore events after as_of before any duplicate handling. Drop exact duplicate rows. If the same event_id still identifies distinct rows, discard every row for that ID and record one DUPLICATE_CONFLICT issue. For non-conflicting IDs, ignore statuses other than the effective status, then validate in this priority: UNKNOWN_ORDER, CURRENCY_MISMATCH, INVALID_AMOUNT (amount_minor must be an integer strictly greater than zero). Record at most one issue per event. Distinct settled refunds for the same order all count. If valid refunds exceed valid captures, keep the actual values and report OVER_REFUND once for that order. Flag OVER_CAPTURE once when captured money exceeds the order's expected amount.

The JSON object has three keys:

- orders: list sorted lexicographically by order_id. Each object has order_id, currency, expected_minor, captured_minor, refunded_minor, net_minor (= captured minus refunded), outstanding_minor (= max(0, expected minus captured)), and state. The state is UNPAID when captured is zero, PARTIAL when positive but below expected, PAID when equal, and OVERPAID when above expected. Include orders without events.
- currencies: list sorted lexicographically by currency. Each object has currency, order_count, expected_minor, captured_minor, refunded_minor, net_minor, outstanding_minor. Aggregate only within each currency.
- issues: list sorted lexicographically by (code,source,id). Each object has code, source, id. Sources are payments, refunds, or orders. Event issues use event_id and order issues use order_id.

Implementation boundaries and public interfaces:

- ingest.py provides load(input_dir) -> (as_of: str, orders: list[dict[str,str]], payments: list[dict[str,str]], refunds: list[dict[str,str]]). orders are raw rows. The other two lists omit events later than as_of and preserve rows still in range for the duplicate rules.
- payments.py provides reconcile_payments(orders, payments) -> (dict[order_id,int], list[issue]).
- refunds.py provides reconcile_refunds(orders, refunds) -> (dict[order_id,int], list[issue]).
- ledger.py provides build_ledger(orders, captures, refunds, payment_issues, refund_issues) -> the required JSON object.
- main.py owns CLI validation, wire-up and JSON emission. It calls the above functions.

The initial plan assigns all five modules to workers, with one owner per module. It may assign several modules to one worker. Declare production dependencies whenever the workers differ: the owner of each event reconciler must wait for ingest, ledger must wait for the two reconcilers, and the CLI owner must wait for ledger. Transitive dependencies count. Keep Task IDs alphanumeric or hyphenated and unique. Supply exactly the listed five source files, all at the root of the submission.

Small illustration (amounts in cents): one USD order for 1000, one captured payment for 900 and two distinct completed refunds for 200 and 150 results in captured=900, refunded=350, net=550, outstanding=100 and state=PARTIAL. A duplicate copy of either refund leaves those amounts the same.
