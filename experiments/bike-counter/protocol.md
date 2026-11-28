# Two shared-bike counters over a Saturday morning

Use the New York and Portland GBFS 2.3 station feeds. Take 35 observations per city five minutes apart, and retain every station counter and the source publication time. The retrieval time alone does not establish freshness. A repeated publication is one edition, regardless of how many times it was fetched. Failed fetches remain missing observations.

The desk assignments will distinguish current rental stock, return capacity, and interval movement. A snapshot records equipment at the station. Trip counts require a trip log. A change in stock can also follow rebalancing, returns and service changes. The observation unit is a station, never a rider. The panel starts before any model sees the records. The model protocols will name the station rules and acceptance tests before collection.

Sources: [New York feed discovery](https://gbfs.citibikenyc.com/gbfs/2.3/gbfs.json), [Portland feed discovery](https://gbfs.biketownpdx.com/gbfs/2.3/gbfs.json).
