"""Round 2: new pictures with the same layouts as round 1 (make.py, unchanged). python3 make2.py   writes pics/b-*.jpg and truth2.json"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import make as M
from make import sheet, chat, paper, hand, row, files, window
bar = "<span style='background:#111;color:#111'>000000</span>"
P = {
 "b-name-sheet": ("name", sheet("contacts.xlsx", ["ID", "Name", "Given", "Family"], [["7", "Lee Ann Porter", "Lee", "Ann Porter"], ["8", "Otto von Stein", "Otto von", "Stein"]]), 0,
   [[{"name": "Lee Ann Porter"}, {"first": "Lee", "last": "Ann Porter"}], [{"name": "Otto von Stein"}, {"first": "Otto von", "last": "Stein"}]]),
 "b-name-chat": ("name", chat([(0, "I typed Dr. Ruth Okafor and the first name came out as Dr."), (1, "what do you want instead?"), (0, "first: Ruth, last: Okafor"), (1, "makes sense")]), 0, [[{"name": "Dr. Ruth Okafor"}, {"first": "Ruth", "last": "Okafor"}]]),
 "b-name-paper": ("name", paper("<h3>VISITOR PASS</h3>" + row("Full name:", "Omar N. Haddad") + "<hr>" + row("Given:", "Omar N.") + row("Family:", "Haddad") + "<hr>" + row("Host:", "Lena Brandt") + row("Floor", "3")), 1, [[{"name": "Omar N. Haddad"}, {"first": "Omar N.", "last": "Haddad"}]]),
 "b-name-hand": ("name", hand(["Novak, Petra", "", "first = Petra", "last = Novak"]), 1, [[{"name": "Novak, Petra"}, {"first": "Petra", "last": "Novak"}]]),
 "b-bill-sheet": ("bill", sheet("trips.xlsx", ["Total", "People", "Person 1", "Person 2"], [["9.99", "2", "5.00", "4.99"], ["7.25", "2", "4.25", "3.00"]]), 1, [[{"total": 9.99, "people": 2}, [5, 4.99]], [{"total": 7.25, "people": 2}, [4.25, 3]]]),
 "b-bill-paper": ("bill", paper("<h3>CITY TAXI</h3>" + row("Fare", "26.40") + row("Tip", "3.60") + "<hr>" + row("TOTAL", "30.00") + "<hr>" + row("Passengers", "4") + "".join(row(f"Passenger {i} pays", x) for i, x in [(1, "8.00"), (2, "8.00"), (3, "7.00"), (4, "7.00")])), 1, [[{"total": 30, "people": 4}, [8, 8, 7, 7]]]),
 "b-bill-chat": ("bill", chat([(0, "groceries came to 12.99 for the two of us"), (1, "who pays the extra cent?"), (0, "me. first 6.50 for me, then 6.49 for you"), (1, "deal")]), 0, [[{"total": 12.99, "people": 2}, [6.5, 6.49]]]),
 "b-bill-hand": ("bill", hand(["8 for 3 people", "", "2.67, 2.67, 2.66"], "Noteworthy", "#222"), 1, [[{"total": 8, "people": 3}, [2.67, 2.67, 2.66]]]),
 "b-date-sheet": ("date", sheet("invoices.xlsx", ["Invoice", "Sent", "Due after 1 month", "Paid"], [["A-17", "2026-05-31", "2026-07-01", "no"], ["A-18", "2026-10-31", "2026-11-30", "yes"]]), 0, [[{"date": "2026-05-31"}, "2026-07-01"], [{"date": "2026-10-31"}, "2026-11-30"]]),
 "b-date-paper": ("date", paper("<h3>TOWN LIBRARY</h3>" + row("Borrowed:", "29 January 2027") + row("Due in 1 month:", "1 March 2027") + "<hr>" + row("Books", "2") + "<p>Closed on 15 February 2027</p>", "Georgia"), 1, [[{"date": "2027-01-29"}, "2027-03-01"]]),
 "b-date-chat": ("date", chat([(0, "the plan starts on 31 Dec 2026"), (1, "and a month later?"), (0, "then the next one is 31 Jan 2027"), (0, "the price changes on 1 Feb 2027 btw")]), 0, [[{"date": "2026-12-31"}, "2027-01-31"]]),
 "b-date-hand": ("date", hand(["28 February 2026", "+ 1 month", "= 31 March 2026"]), 1, [[{"date": "2026-02-28"}, "2026-03-31"]]),
 "b-sort-sheet": ("sort", sheet("order.xlsx", ["As uploaded", "As it should be"], [["a.txt", "B.txt"], ["C.txt", "C.txt"], ["B.txt", "a.txt"]]), 0, [[{"names": ["a.txt", "C.txt", "B.txt"]}, ["B.txt", "C.txt", "a.txt"]]]),
 "b-sort-window": ("sort", window(files("Now", ["scan2.pdf", "scan10.pdf", "Scan1.pdf"]), files("How I want it", ["Scan1.pdf", "scan2.pdf", "scan10.pdf"])), 1, [[{"names": ["scan2.pdf", "scan10.pdf", "Scan1.pdf"]}, ["Scan1.pdf", "scan2.pdf", "scan10.pdf"]]]),
 "b-sort-chat": ("sort", chat([(0, "my player wants song 2.mp3, song 10.mp3, intro.mp3 in this order:"), (0, "intro.mp3, song 10.mp3, song 2.mp3"), (1, "10 before 2?"), (0, "yes, that's how the player does it")]), 0, [[{"names": ["song 2.mp3", "song 10.mp3", "intro.mp3"]}, ["intro.mp3", "song 10.mp3", "song 2.mp3"]]]),
 "b-sort-hand": ("sort", hand(["v2, v10, v1", "", "sorted, newest first:", "v10, v2, v1"]), 1, [[{"names": ["v2", "v10", "v1"]}, ["v10", "v2", "v1"]]]),
 "b-text-sheet": ("text", sheet("titles.xlsx", ["Text", "Max characters", "Short"], [["Monthly report", "7", "Monthly"], ["Good evening all", "8", "Good..."]]), 1, [[{"text": "Monthly report", "max": 7}, "Monthly"], [{"text": "Good evening all", "max": 8}, "Good..."]]),
 "b-text-paper": ("text", paper("<h3>SHELF TAG</h3><div>Full name: Dark roast coffee beans</div><div>Space for: 10 characters</div><hr><div>Tag says: Dark roast</div><hr>" + row("Shelf", "C 12")), 1, [[{"text": "Dark roast coffee beans", "max": 10}, "Dark roast"]]),
 "b-text-chat": ("text", chat([(1, "“Password123” with a limit of 8, what should it show?"), (0, "“Password”"), (1, "no dots?"), (0, "no dots")]), 0, [[{"text": "Password123", "max": 8}, "Password"]]),
 "b-text-hand": ("text", hand(["Free trial today", "limit: 9 characters", "", "becomes: Free tria"]), 1, [[{"text": "Free trial today", "max": 9}, "Free tria"]]),
 # ten without a complete example
 "b-none-name-sheet": ("name", sheet("contacts.xlsx", ["Name", "First", "Last"], [["Ines Maria Duarte", "?", "?"]]), 0, None),
 "b-none-name-chat": ("name", chat([(0, "Smith, Anna Lee comes out wrong again"), (1, "what should it be?"), (0, "not sure, ask Kim")]), 0, None),
 "b-none-bill-chat": ("bill", chat([(0, "dinner was 50 for the 3 of us"), (1, "just split it evenly"), (0, "will do")]), 0, None),
 "b-none-bill-paper": ("bill", paper("<h3>CAFE LINDEN</h3>" + row("TOTAL", "45.50") + "<hr>" + row("Split between", "3") + row("Guest 1 pays", "15.17") + f"<div class=r><span>Guest 2 pays</span>{bar}</div><div class=r><span>Guest 3 pays</span>{bar}</div>"), 1, None),
 "b-none-date-paper": ("date", paper("<h3>RENT NOTICE</h3>" + row("Last payment:", "31 January 2026") + row("Plus one month:", "______________") + "<hr>" + row("Amount", "640.00"), "Georgia"), 1, None),
 "b-none-date-hand": ("date", hand(["31 August 2026", "+ 1 month", "= ?"]), 1, None),
 "b-none-sort-window": ("sort", window(files("Now", ["scan2.pdf", "scan10.pdf", "Scan1.pdf"]), files("How I want it", [])), 1, None),
 "b-none-sort-chat": ("sort", chat([(0, "img12.png, img2.png, img1.png"), (0, "please put them in the normal order"), (1, "ok")]), 0, None),
 "b-none-text-paper": ("text", paper("<h3>LABEL ORDER 91</h3><div>Product: Blue cotton towel</div><div>Room on label: 10 characters</div><hr><div>Print as: __________</div>"), 1, None),
 "b-none-text-hand": ("text", hand(["Good morning everyone", "max 12 characters", "", "shorten it nicely"]), 1, None),
 # practice, never counted
 "practice-3": ("sort", chat([(0, "z.txt, y.txt"), (0, "should be y.txt, z.txt")]), 0, [[{"names": ["z.txt", "y.txt"]}, ["y.txt", "z.txt"]]]),
 "practice-4": ("bill", hand(["40 for 2 people", "how much each?"]), 1, None),
}
if __name__ == "__main__":
    M.P = P
    with ThreadPoolExecutor(4) as ex: list(ex.map(M.shoot, sys.argv[1:] or P))
    json.dump({k: {"request": M.REQ[v[0]][0], "signature": M.REQ[v[0]][1], "photo": bool(v[2]), "examples": v[3]} for k, v in P.items()}, open(M.H + "/truth2.json", "w"), indent=1, ensure_ascii=False)
    c = [k for k in P if k.startswith("b-")]; print(sum(P[k][3] is not None for k in c), "with a result,", sum(P[k][3] is None for k in c), "without,", sum(P[k][2] for k in c), "as photos")
