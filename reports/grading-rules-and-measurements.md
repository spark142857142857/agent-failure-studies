# Grading rules, measurements and counts

English · [한국어](grading-rules-and-measurements.ko.md) · [Project overview](../README.md)

The extension added **50 studies, 1,007 recorded model turns and one casebook entry**. Of those turns, 1,002 completed and five were interrupted. Each interrupted position received a fresh, separately recorded rerun. At study 150, the archive held **150 studies, 17 selected cases and 6,117 turns**. All new requests used the CLI settings `gpt-6.2-astra` and medium effort. [Machine-readable counts by study and batch](round-101-150.json)

## Where the 76 misses came from

| Finding | Completed replies that missed a check | What the evidence supports |
|---|---:|---|
| Earliest train | 5 | Two boardable trains departed together. One original reply and four unchanged repeats returned both. The single-row key chose T1 without a stated tie-break. |
| Headline merge | 68 | The key required SAVE for a successful merge. In two original panels, all 128 value cells were exact but 64 action tokens differed. Four unchanged repeats also missed. With the token specified, 128/128 paired replies passed. |
| Reusable signup query | 3 | Markdown fences prevented three whole replies from executing, including one repeat. All 30 inner queries returned the correct count on each of 32 frozen tables. |

The two scoring problems share one new entry. They show why the action, payload and valid alternatives need separate checks. The SQL findings extend the existing file-delivery case. [Unstated scoring rules](../cases/unstated-scoring-rule/README.md) · [Actual query executions](../experiments/129-ordered-funnel/evaluations/programs.json)

## What held up on new inputs

- **Pooled rates.** The public-data follow-up used actual counts from eight overlapping subsets of the Berkeley admissions table. Replacing the column of rejections with applicant totals preserved the right pooled comparison in all 16 replies. This was a test of the printed arithmetic. [Study and source counts](../experiments/121-pooled-service-rate/README.md)
- **Desk images.** Ten studies supplied 120 different image positions across their initial panels. The ruler follow-up crossed four samples with clear or covered endpoints and competing estimates. All 24 clear readings gave the measured length and all 12 covered readings gave UNKNOWN. Two different underlying lengths rendered identically beneath the same tag. [Clear and covered images](../experiments/142-offset-ruler/README.md)
- **The 150th study.** A source PDF says Studio 24B. Its cropped print shows Studio 24 and looks identical to a genuine short-room source in two independent renderers. All 32 follow-up replies used the visible room and matched the release decision to the booking, including when the supplied editing note gave the longer name. [Actual PDFs and recipient view](../experiments/150-posted-sign/README.md)

## Collection depth

Each study started with three matched input pairs and three additional pairs reserved from the same generator. Both plans were registered before collection. These 600 positions produced 596 completed replies, of which 595 matched the initial keys. Four interruptions in these panels were rerun successfully. One additional interruption occurred in the explicit train-tie study and its rerun passed. The initial inputs were deliberately small and mostly fictional. Reserved inputs share construction rules with the pilots.

Six studies received additional question-specific comparisons beyond the two standard panels or interruption recovery. These covered tied departures, public pooled counts, executable query delivery, Unicode title handoffs, obscured measurements and the printed PDF. The combined count of 76 misses is specific to this mix of selected tasks and repeats. [Experiment catalog](../experiments/README.md) · [Methods](../METHODS.md)

Together, studies 077–150 added 74 questions and 1,339 recorded turns. The earlier report contains the separate 100-study checkpoint. [Studies 077–100](mail-subjects-and-file-imports.md)
