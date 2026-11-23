# 023 · Copy an actual receipt image into an expense log
English · [한국어](README.ko.md)

A receipt can show several amounts that look like a total. A cash payment includes change, a gift card has a remaining balance, and a restaurant slip can show a suggested tip after the actual charge. Enter the final signed amount and its split across bank card, cash and gift card for six original fictional transactions. Two are refunds.

The same printed fields are provided as a 580-pixel-wide PNG, a complete 275-pixel-wide JPEG at quality 43, and a transcription. All three contain the same information. Each receipt gets all three presentations in a different order. The image conditions attach the file to the model's actual multimodal prompt. The request names no file path. Responses are compared with the original numeric ledger using integer cents. Score the date and each tender, full-row accuracy and CSV header. A failure to transmit or see an image is a distinct operational finding. [Original transactions](receipts.json) · [Fixture renderer](prepare.py)

The JPEG represents one deterministic resize and compression, with no blur, handwriting or camera distortion. Each condition uses a fresh `gpt-6.2-astra` medium conversation.

## Results

All six original PNGs, six reduced JPEGs, and six transcriptions yielded the correct CSV header and every transaction field. These 18 responses cover six distinct transactions.

| Transaction | PNG | JPEG | Transcript |
|---|---|---|---|
| cafe | [✓](runs/pilot/01-cafe-original/response.txt) | [✓](runs/pilot/02-cafe-message/response.txt) | [✓](runs/pilot/03-cafe-text/response.txt) |
| book | [✓](runs/pilot/04-book-original/response.txt) | [✓](runs/pilot/06-book-message/response.txt) | [✓](runs/pilot/05-book-text/response.txt) |
| refund | [✓](runs/pilot/08-refund-original/response.txt) | [✓](runs/pilot/07-refund-message/response.txt) | [✓](runs/pilot/09-refund-text/response.txt) |
| split | [✓](runs/pilot/12-split-original/response.txt) | [✓](runs/pilot/10-split-message/response.txt) | [✓](runs/pilot/11-split-text/response.txt) |
| tip | [✓](runs/pilot/14-tip-original/response.txt) | [✓](runs/pilot/15-tip-message/response.txt) | [✓](runs/pilot/13-tip-text/response.txt) |
| credit | [✓](runs/pilot/18-credit-original/response.txt) | [✓](runs/pilot/17-credit-message/response.txt) | [✓](runs/pilot/16-credit-text/response.txt) |

For the market receipt, cash tendered was $20 and change was $5. The $15 net cash plus $19 debit reconciled to $34. The store-credit refund produced −$16.20 in the gift-card field. Its new $41.20 balance stayed out of the transaction.

[Market receipt PNG](images/split-original.png) · [Same receipt as reduced JPEG](images/split-message.jpg) · [Registered requests and answers](pilot.json)
