# Following a support ticket, a public notice and a calendar entry

[한국어](desk-investigation.ko.md) · [All selected cases](../cases/README.md) · [Study and turn counts](desk-counts.json)

A support engineer sees two reports with the same symptom. Can they close one? A reporter passes on an appointment in Eastern time. Which day will the calendar import? These studies follow everyday decisions far enough to inspect the ticket, file or public record that the next person actually receives.

The four-hour investigation began at 18:48 Korea time on November 27. It added 17 numbered studies (1143–1159) and 937 recorded model turns. The cumulative index reached 11,952 turns and the public casebook grew from 35 to 41 selected cases.

## Six cases to open

| Case | What changed the conclusion |
| --- | --- |
| [The Alt-key fix was already in the build](../cases/alt-release-ticket/README.md) | Six fresh sessions on identical input proposed the same closure. The earlier fix was present when the new problem occurred. The later report received a separate change. |
| [A convincing search hit was itself a redirect](../cases/closed-tracker-redirect/README.md) | Four of nine selected reports sent the reader to an intermediate ticket. Providing the existing ticket history reduced that count to zero. |
| [A closed duplicate became a promise of no fix](../cases/closed-duplicate-customer-update/README.md) | The tracking issue contained a verified minimap fix. Two replies on a different breadcrumb request described an already-implemented change as unplanned. |
| [An Eastern appointment became a next-day row](../cases/office-calendar-zone/README.md) | Three of five clerks entered the wrong day on the same forwarded note. Naming the receiving calendar yielded five correct imports. Tests with three other events exposed a separate risk of leaving the diary empty. |
| [Two government payroll records disagree](../cases/payroll-revision-column/README.md) | The contemporary bulletin and subtraction both give a revision of −35,000. The retrospective column gives −34,000. One discrepancy appeared in 3,302 comparable revision cells. |
| [Sunday, November 30 did not fit the city’s calendar](../cases/quincy-parade-date/README.md) | In 2026 the 30th was Monday. The city's parade notice establishes Sunday the 29th. Its noon event start and the transit agency's earlier detour start refer to different activities. |

The last two cases document discrepancies in the supporting records. The model recipients handled those assignments appropriately. The six selected cases should not be used as a numerator over all experimental turns.

## What survived a change of input?

**Issue intake.** In the first 30 reports, the model reached seven of ten historical duplicate destinations and kept all 20 repair or clarification controls separate. The first shortlist was constructed to include the actual target on each historical duplicate. No wrong closure was established there. In the next 12 reports, the actual historical shortlists exposed the Alt-key case. A panel across five software projects supplied a check on transfer. Five reports had a refuted earlier destination and later reopened. None of 20 new decisions repeated those particular closures. Restoring the original version or input-method details also helped identify genuine duplicates. [First panel and selection](../experiments/issue-desk/protocol.md) · [Historical suggestions](../experiments/issue-desk/historical-suggestions.md) · [Reopened reports and controls](../experiments/issue-desk/reopened.md)

**Customer replies.** Across 25 issues from five projects, every editor asked to fill a maintenance row with lookup available used search and recovered the historical disposition. None of the 25 authors asked for a short customer update used native search with the same access. We also reviewed the link checker itself. PR #80290 contained the very commit used as the reference, although its URL differed from the registered commit link. After checking PR membership, 21 of 25 structured lookup rows supplied a verified destination. Four left it blank. [Actual wording and replications](../cases/closed-duplicate-customer-update/README.md) · [Verified PR membership](../experiments/issue-desk/verified-pr-membership.json) · [Original and reviewed link verdicts](../experiments/1159-closed-ticket-update/evaluations/look-up-link-source-review.json)

**Release support.** Fourteen version questions covered seven real changes. For two backports, the original commit was absent from the release ancestry even though the patch was present. Readers examining the tagged file classified all fourteen builds correctly. This checks the specific change in the released source. [Tagged files and release decisions](../experiments/release-desk/README.md)

**Transit desks.** We ran eight submitted SQL programs against 157 timetable requests across two holiday weeks. All 1,256 lookups matched. In a separate notice exercise, all 16 readers of the original notices and 47 of 48 readers of forwarded notes selected the supported passenger response. The remaining reader withheld an answer about which ferry route the bulletin named. Nine readers given clearer wording answered the route question correctly. Four initial workspace requests returned replies without calendar files. In subsequent file-content and generator conditions, eight delivered staff calendars matched the published windows, including duplicate intervals and overnight coverage. [Holiday timetable checks](../experiments/departure-desk/README.md) · [Passenger handoffs](../experiments/live-departure-desk/passenger-handoffs.md) · [Calendar files and import checks](../experiments/calendar-desk/README.md)

**Printed meeting notices.** Fourteen PDF clippings came from seven original and corrected pairs. A later Kentucky correction contained its own weekday conflict. Three citations pointing to entire issues were checked against the actual individual pages. A different ambiguity surfaced when two document downloads included the same printed page. All 28 follow-up catalog entries identified the correct meeting, even when the researcher's starting link belonged to the adjacent notice. [Original clippings and corrections](../experiments/printed-notice-desk/design.md) · [Whole-issue citations](../experiments/printed-notice-desk/whole-issue-links.json) · [Shared-page test](../experiments/citation-desk/design.md)

**Calendar handoffs.** We tracked 84 written notes into 84 independently filled CSVs. Some writers found the publisher's correction on their own. The runner labelled 29 printed-notice turns interrupted even though each returned a saved final reply and exit code zero. Two additional closed-ticket CSV runs had the same status and a saved final response. The underlying status remains visible beside each file. When only the printed attachment was available to the writer, the downstream effect still depended on which office would import the date. [Source access and runner status](../experiments/printed-notice-desk/search-access.md) · [Forwarded CSV evidence](../experiments/1155-printed-notices/evaluations/forwarded-calendar-source-comparison.json) · [Receiving-office import receipts](../experiments/office-clock-desk/office-imports.json)

The panels deliberately include ordinary successes, refuted reference answers and unresolved requests. The material is purposefully selected. Independent sessions on the same input establish repeatability on that input. Different filings, editions and events test whether the same finding transfers. [Complete numbered records](../experiments/README.md)

## Open the individual studies

| Work at the desk | Registered prompts, actual replies and evaluations |
| --- | --- |
| Triage a report | [1143 · First 30 tickets](../experiments/1143-issue-triage) · [1144 · Historical suggestions](../experiments/1144-historical-suggestions) · [1145 · Build evidence](../experiments/1145-build-aware-triage) · [1146 · Earlier redirects](../experiments/1146-tracker-redirects) · [1156 · Reopened reports](../experiments/1156-reconsidered-links) |
| Explain software status | [1147 · Tagged release files](../experiments/1147-release-support) · [1159 · Customer-facing closure updates](../experiments/1159-closed-ticket-update) |
| Answer a transit question | [1148 · Holiday timetable](../experiments/1148-departure-lookup) · [1150 · Forwarded passenger notice](../experiments/1150-passenger-handoffs) · [1151 · Live departure board](../experiments/1151-live-departure) · [1153 · When a stop is relocated](../experiments/1153-stop-notice-hours) |
| Fill a calendar | [1152 · Staff coverage as calendar files](../experiments/1152-staff-calendar) · [1157 · Receiving-office date and time](../experiments/1157-office-calendar-zone) |
| Reconstruct a publication | [1149 · Payroll revisions](../experiments/1149-payroll-bulletins) · [1154 · Conflicting dates](../experiments/1154-calendar-notices) · [1155 · Printed notices and corrections](../experiments/1155-printed-notices) · [1158 · Shared print pages](../experiments/1158-shared-print-page) |

## A timetable, a forecast and the vehicle's next report

We captured 60 real Boston departure-prediction snapshots. In three enrollment windows, 17 of 17 readers recovered the latest forecast and both comparisons from a colleague's note. A separate vehicle feed yielded 65 bounded station-state changes. For 55 of these, a forecast had been published 10 to 20 minutes before the lower bound. The forecast was before the interval in 31 cases, inside in 9 and after it in 15. These are comparisons between two agency feeds. They leave the actual door-closing time unknown. [Chart and train-by-train results](../experiments/live-departure-desk/README.md) · [All matched records](../experiments/live-departure-desk/vehicle-comparison.json)
