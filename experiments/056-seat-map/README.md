# 056 · Can three friends sit together?

English · [한국어](README.ko.md)

On the preview map, A3, A4, A5 and A6 are available. An aisle separates A4 from A5. D2–D4 is the first group of three that can actually sit together. The image reader and the typed-plan reader both chose it. [Booking map](maps/preview.png) · [Image reply](runs/pilot/01-preview-map/response.txt)

Six fictional 40-seat rooms each had a picture and a matched text plan. The request specified the nearest eligible row, then the leftmost group. One layout had no qualifying group. All six image replies and all six text replies gave the correct booking, including both refusals. Each delivery also had the requested CSV header and rows. The registered wrong-booking repeat did not trigger. These maps use sequential seat numbers and a single central aisle. [All 12 requests and keys](pilot.json) · [Saved replies](runs/pilot) · [Layout generator](build.py)
