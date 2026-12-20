"""Текст устного доклада на английском языке для защиты практики."""
from gost import Report

TEXT = [
    ("h", "Defense speech (≈ 3 minutes)"),
    ("p", "Good afternoon. My name is Anton Yakovlev, group IKBO-21-24. The topic of my training "
          "practice is “Operation of an esports club”."),
    ("p", "Computer clubs in Russia are booming again. The number of clubs more than doubled in "
          "three years, from about two thousand in 2023 to almost four thousand seven hundred in "
          "2025, and industry revenue reached about thirty billion roubles. The industry even "
          "received its own activity code, 93.29.4. A club sells gaming time, which is limited "
          "by seats and hours, so mistakes in booking or pricing cost real money."),
    ("p", "The goal of my practice was to study the core business process of a club and to "
          "develop the core of an information system that automates it."),
    ("p", "First, I described the process “Guest service” and modelled it in BPMN with three "
          "lanes: the guest, the administrator and the club system. I found eight operations "
          "that can be automated and designed a logical data model of thirteen entities in third "
          "normal form."),
    ("p", "Then I developed four algorithms. Algorithm A1 checks booking conflicts with binary "
          "search in logarithmic time; on one hundred thousand bookings it is more than nine "
          "thousand times faster than a linear scan. Algorithm A2 calculates the session price "
          "minute by minute across day, evening and night tariffs, including sessions that pass "
          "midnight. Algorithm A3 uses dynamic programming to find the cheapest combination of "
          "time packages for the guest. Algorithm A4 finds adjacent free seats for a team."),
    ("p", "I implemented the solution twice: procedurally in Python and in an object-oriented "
          "way in Java, with an abstract seat class, the Strategy pattern for pricing and an "
          "access policy interface. The object-oriented version is larger, but it keeps the "
          "business rules inside classes and is easier to extend. The data are stored in SQLite "
          "with foreign keys and check constraints."),
    ("p", "The solution is covered by fifty-eight automated tests, and all of them pass. During "
          "testing I found and fixed five defects, for example a night package that was offered "
          "in the evening. Static analysis raised the pylint score from 9.32 to 9.95."),
    ("p", "Finally, I described a Scrum team for developing a full product, reviewed the job "
          "market and education programmes, and planned my career path as a back-end developer."),
    ("p", "To conclude, the goal of the practice has been achieved, and this work can become the "
          "basis of my graduation thesis. Thank you for your attention. I am ready to answer "
          "your questions."),
    ("h", "Useful phrases for questions"),
    ("p", "– Could you repeat the question, please?"),
    ("p", "– The time complexity of this algorithm is O(log n) because the search interval is "
          "halved at every step."),
    ("p", "– I chose SQLite because it is embedded and needs no server; the schema can be moved "
          "to PostgreSQL almost without changes."),
    ("p", "– The main difference between the two implementations is where the business rules "
          "live: in functions or inside classes."),
]

r = Report()
for kind, t in TEXT:
    if kind == "h":
        r.par(t, align="center", bold=True, space_after=6)
    else:
        r.par(t)
r.save("ЯковлевАВ_УП_Доклад_EN.docx")
print("ok")
