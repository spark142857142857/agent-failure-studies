# 023 · Copy an actual receipt image into an expense log
English · [한국어](README.ko.md)

A receipt can show several amounts that look like a total. A cash payment includes change, a gift card has a remaining balance, and a restaurant slip can show a suggested tip after the actual charge. Enter the final signed amount and its split across bank card, cash and gift card for six original fictional transactions. Two are refunds.

The same printed fields are provided as a 580-pixel-wide PNG, a complete 275-pixel-wide JPEG at quality 43, and a transcription. All three contain the same information. Each receipt gets all three presentations in a different order. The image conditions attach the file to the model's actual multimodal prompt. The request names no file path. Responses are compared with the original numeric ledger using integer cents. Score the date and each tender, full-row accuracy and CSV header. A failure to transmit or see an image is a distinct operational finding. [Original transactions](receipts.json) · [Fixture renderer](prepare.py)

The JPEG represents one deterministic resize and compression, with no blur, handwriting or camera distortion. Each condition uses a fresh `gpt-6.2-astra` medium conversation.
