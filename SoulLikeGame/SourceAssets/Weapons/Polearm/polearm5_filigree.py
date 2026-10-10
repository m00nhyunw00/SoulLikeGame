"""Ordered cast-brass tracery: one spine, three repeated arches, pierced rims."""
paths=[
 ([(229,199),(244,185),(257,169),(266,151),(272,135),(282,124),(297,118),(316,108),(336,91),(355,66),(378,31)],.30,.085),
 ([(237,195),(251,181),(265,165),(275,146),(285,133),(300,128),(316,118),(336,103),(354,83),(372,54)],.21,.065),
 # Repeated nested arches follow the same direction and spacing along the spine.
 ([(269,116),(280,121),(294,124),(307,121),(319,111),(326,99),(328,85)],.22,.07),
 ([(289,108),(301,112),(314,110),(327,104),(340,91),(346,76),(346,67)],.22,.07),
 ([(309,96),(320,100),(332,96),(344,85),(355,68),(357,59)],.22,.07),
 # The lower hook has one clean sweep instead of several crossing loops.
 ([(265,148),(275,142),(285,141),(295,146),(305,159),(323,176)],.24,.075),
 # Crown rays lead into the actual rear spikes, without a star drawn over them.
 ([(269,133),(260,134),(250,136),(238,138)],.14,.055),
 ([(271,127),(260,126),(249,124),(239,124)],.14,.055),
 ([(276,120),(267,113),(254,103),(247,98)],.14,.055),
 ([(281,115),(282,104),(282,90),(281,76)],.14,.055),
]
for i,(path,width,rise) in enumerate(paths):
 relief('Ordered flowing brass tracery '+str(i),[P(q) for q in path],width,rise,5,support,steps=9)
for points in holes:
 pts=[Vector(P(q)) for q in points];centre=sum(pts,Vector((0,0)))/len(pts)
 # The rim sits outside the bevel, so its entire section rests on solid metal.
 loop=[tuple(p+(p-centre).normalized()*.76) for p in pts]
 relief('Continuous pierced leaf rim',loop+[loop[0]],.20,.065,5,support,steps=9)
# Small opposed leaves give the lower junction a clear botanical motif.
for path in [[(268,146),(265,151),(259,158),(256,166)],[(280,136),(282,144),(279,153),(274,159)]]:
 relief('Lower leaf scroll',[P(q) for q in path],.17,.065,5,support,steps=9)
