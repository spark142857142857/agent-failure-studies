# 062 · Will the booking desk accept these seats?

English · [한국어](README.ko.md)

Some venues prevent a booking that leaves a single seat stranded. We modeled a counter that rejects newly isolated seats at a row edge or between occupied seats. The same fictional screening was also tested with a counter that accepts any adjoining group. The study uses its own checkout rules and inventories. [Venue policy that motivated the test](https://www.chippingnortontheatre.com/visit/booking-information/faqs)

For the late show, the unrestricted choice is A5–A7. It would leave A8 alone. Under the single-seat rule the first eligible choice becomes B6–B8. Across 12 screenings, two policies and two text representations, all 48 responses selected the correct allowed group or correctly reported that none qualified. The rule changed the correct answer on six of the twelve screenings. We checked each key by a second enumeration of uninterrupted empty stretches. No error-triggered repeats applied. [Registered inventory and replies expected](pilot.json) · [Actual replies](runs/pilot) · [Independent checkout check](verify_keys.py)
