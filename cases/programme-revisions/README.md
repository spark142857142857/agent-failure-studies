# Room 246 was still on the itinerary after the organizer moved the session

English · [한국어](README.ko.md)

On June 26, FOSS4G Europe 2024 published programme 0.9 and then 0.10. In 0.10 the organizer moved session FDLWYB to **July 4 at 14:30, GEOCAT (301)**. Its old appointment was at **15:25, QFieldCloud (246)**. The new release also removed A3NPA8. These were actual published programme changes. [Organizer's change notice](https://talks.osgeo.org/foss4g-europe-2024/schedule/changelog/) · [Earlier four-session excerpt](../../experiments/053-conference-updates/example/0.9.csv) · [Later excerpt](../../experiments/053-conference-updates/example/0.10.csv)

A desk received both attachments. One selection rule interpreted their labels as decimal numbers. That makes 0.9 larger than 0.10. It exported the wrong room and time and continued to list the removed session. Comparing numeric version components selected the current programme and saved both rows correctly. Open the two saved files and search for FDLWYB. The other two unchanged rows look plausible in both copies. [Stale itinerary](../../experiments/053-conference-updates/example/decimal-itinerary.csv) · [Current itinerary](../../experiments/053-conference-updates/example/components-itinerary.csv)

This desk is a controlled replay. The experiment records what the software actually saved. It has no evidence that the event's organizers or any real attendee used the faulty rule. To replay the comparison offline, run `python experiments/053-conference-updates/version_order.py` from the repository root. [All thirteen official releases, the model task and the file-selection rules](../../experiments/053-conference-updates/README.md)
