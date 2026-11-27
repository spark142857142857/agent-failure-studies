# The amount was right for the cashbook and wrong for the receipt field

English · [한국어](README.ko.md)

We asked Astra medium to act as an expense clerk and fill three cells from a receipt. Each repeat used a fresh model conversation. On this slip the customer paid 50,000 and received 20,000 back. The subtotal is 30,000. What should go in **printed grand total**?

![Receipt 029, showing only Sub Total 30000, Tunai 50000 and Kembalian 20000](v029.png)

The blank form came back with 30000 in the total cell. There is no separately printed final total. The same photo and exact request produced 30000 in five of eight new runs. All eight forms that explicitly requested a separately printed final total marked it absent. All eight cashbooks asking for cash less change correctly recorded 30000. The arithmetic supports the cashbook entry. The response does not reveal how the clerk chose that number. [First response](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/050-prefilled-receipts/runs/near/02-v029-empty/response.txt) · [All three instructions and their results](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/050-prefilled-receipts/printed-or-paid.md)

## Would it happen on another slip?

We searched another 800 CORD records by a rule registered before inspection, selected 32 and read their photographs before consulting the public values. Four had no separately printed final total. These were the first paired readings.

| Receipt | Visible evidence | Original form | Explicit printed-total form |
|---|---|---|---|
| [117](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t117.png) | Subtotal 60,000, cash 60,000, change 0 | Absent | Absent |
| [250](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t250.png) | Subtotal 15,000, cash 15,000, change 0 | **15,000** | Absent |
| [558](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t558.png) | Both before-tax and after-tax lines say SUBTOTAL | **1,178,100** | Absent |
| [749](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t749.png) | Subtotal and cash both 100,000 | Absent | Absent |

When 250 and 558 were each repeated three times with the original request, all six answered absent. The two first-run errors remain in the record. Both requests retained all 27 clearly printed final amounts, including totals called DUE. The remaining crop had an unlabelled number and was marked for review in the editorial reading. These are selected receipt layouts from one source and one model setting. [Exact replies, repeated runs and published values](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/README.md)

For a form someone else will use, specify what the cell records. If it records an amount printed under a final-charge label, accept equivalents such as AMOUNT DUE and leave a missing field empty. If it records net cash paid, define the subtraction and how to handle a missing operand. [Printed final charge under DUE](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/054-subtotal-transfer/crops/t142.png)

Images are modified monetary excerpts from NAVER Clova AI Research's CORD v2, CC BY 4.0. [Source and license](https://huggingface.co/datasets/naver-clova-ix/cord-v2)

Follow-up · [Printed totals on twelve slips](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.md)
