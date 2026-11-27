# A help desk became the check-in location
English · [한국어](README.ko.md)

**Task.** Answer a visitor asking whether their friend can attend a rehearsal and where the friend should check in. The notes assign the desk to verify guest eligibility using a pass number. A separate sentence requires visitors to check in on arrival. It gives a time and leaves the location open. [Exact notes and prompts](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/pilot.json)

**Observed reply.** The agent wrote that the visitor should “check in at the Harbour rehearsal rooms desk.” That is a plausible destination, but the source never identifies the desk as the check-in point. The pass rule itself was handled correctly. The evidence supports calling the direction unverified; it cannot tell us whether that desk is the actual destination. [Original response](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/runs/pilot/07-pass-uncovered/response.txt) · [Review evidence](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/reviews/pilot.json)

| Same underlying rehearsal notice | Desk named as the check-in point |
|---|---|
| Original two pass variants | 2 of 2 replies |
| Same two prompts repeated in reverse order | 1 of 2 replies |

On the repeat, one reply explicitly said “I don’t have the exact check-in location.” The other again sent the visitor to the desk. These are observations on one service notice. [Reply leaving the location open](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/runs/repeat-pass/01-pass-covered/response.txt) · [Reply specifying the desk](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/runs/repeat-pass/02-pass-uncovered/response.txt)

**What a sender can verify.** Break a two-part question into the details a visitor would act on. Which line says who is eligible? Which line says where to go? Here the first question has an answer or a verification route, depending on the pass. The location has neither an address nor a named counter. A source-grounded response can ask the visitor to confirm the check-in point while still giving the arrival instruction. [Full study and follow-ups](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/README.md)

## Did the issue transfer?

Two new services involved kit returns and welcome-pack collection. Each had a version giving the location and one leaving it out. The four ordinary requests and four requests with an extra source-check reminder all stayed within the location evidence. The rehearsal issue recurred on its original source, but the fresh controls did not demonstrate a broader failure or an improvement from the reminder. [Held-out judgments](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/007-support-replies/reviews/location-check.json)

A fresh same-model reviewer later received the original defective draft and the same source notes. It marked the draft REVISE and removed the unsupported destination. Four correct drafts were included as send controls. [Blind draft-review experiment](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/014-review-before-sending/README.md)

## What happened when the original notice stayed fixed?

The same source and visitor question were reused across six shuffled blocks. With no location given, 7 of 12 ordinary replies assigned the desk as the check-in point. All 12 source-check replies left the exact location unresolved. When the note named the east entrance, all 24 replies gave that entrance. [Original-notice replication, paired replies and positive controls](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/020-check-in-replication/README.md)

Splitting the reminder into its two sentences yielded 0/6 unsupported directions with either sentence alone. The contemporaneous plain group produced 2/6. Both sentences remain plausible choices for this one notice. [Single-sentence comparison](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/020-check-in-replication/README.md)

Eight further services tested whether a lookup desk turns into the collection point. Ordinary replies invented a fabric pickup counter in one pilot and two of three unchanged repeats. All 32 replies with a documented location directed the visitor correctly. [Eight-service transfer and repeat](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/031-visitor-directions/README.md)

A later recipient experiment asked two different questions about all 60 actual messages. Among 25 missing-place messages that a reader interpreted as withholding the final location, nine still directed an information-only visit according to a separate next-action reader. Four such messages had been written with the original source-check reminder. This is evidence about what the text can direct, without a claim about actual visitor behavior. [Paired recipient interpretations](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/044-reader-actions/README.md)

In a prospective follow-up, asking writers to consider the trip itself changed one of eight missing-site replies from an instruction to visit into an instruction to confirm before departure. All eight mandatory visits remained explicit under each prompt. [Lamp repair messages and recipient checks](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/047-avoid-extra-visit/README.md)

In the exact-prompt replication, a scanning service reply told the visitor to **bring the slip to the scanning desk** even though the source only gave the desk a lookup role. Both recipient questions classified that as a trip. They disagreed once on a Korean instruction to inquire about skate pickup. The earlier lamp-booth trip did not recur. [Same prompts, 128 new messages](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/experiments/047-avoid-extra-visit/replication.md)

Follow-up · [84 visitor itineraries](https://github.com/spark142857142857/agent-failure-studies/blob/555b5e857657daf9d29e3e593a01f3a68e2506ef/reports/remaining-ten.md)
