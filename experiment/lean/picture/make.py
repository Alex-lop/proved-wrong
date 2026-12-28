"""The pictures for RULE.md: HTML to PNG in headless Chrome, then tilt, blur and shadow for the ones that pretend to be photos.
All made up: no real receipts, no real people. python3 make.py   writes pics/*.jpg and truth.json"""
import html, json, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(H + "/pics", exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
REQ = {"name": ("split a full name", "function f(name)  // name: string; returns {first: string, last: string}"),
       "bill": ("split a bill between friends", "function f(total, people)  // total: number like 45.5; people: number; returns an array, what each person pays"),
       "date": ("add a month to a date", 'function f(date)  // date: string like "2026-12-31"; returns a string in the same form'),
       "sort": ("sort a list of file names", "function f(names)  // names: array of strings; returns an array of strings"),
       "text": ("shorten a text to fit", "function f(text, max)  // text: string; max: number of characters; returns a string")}
e = html.escape

def sheet(title, head, rows):
    cols = "".join(f"<th>{c}</th>" for c in "ABCDEFGH"[:len(head)])
    body = "".join(f"<tr><td class=n>{i}</td>" + "".join(f"<td>{e(str(c))}</td>" for c in r) + "</tr>" for i, r in enumerate([head] + rows, 1))
    body += "".join(f"<tr><td class=n>{i}</td>" + "<td></td>" * len(head) + "</tr>" for i in range(len(rows) + 2, len(rows) + 6))
    return f"""<style>body{{margin:0;font:15px Arial;background:#fff}}.bar{{background:#1e7145;color:#fff;padding:9px 14px}}.f{{padding:6px 14px;border-bottom:1px solid #ccc;color:#666;font:13px Arial}}
table{{border-collapse:collapse}}th,td{{border:1px solid #d5d5d5;padding:5px 12px;min-width:86px;text-align:left;height:18px}}th,.n{{background:#f2f2f2;color:#555;font-weight:400;text-align:center;min-width:30px}}tr:nth-child(2) td:not(.n){{font-weight:700}}</style>
<div class=bar>{e(title)}</div><div class=f>fx</div><table><tr><th></th>{cols}</tr>{body}</table>"""

def chat(msgs, who="Sam"):
    b = "".join(f"<div class='m {'me' if me else ''}'>{e(t)}</div>" for me, t in msgs)
    return f"""<style>body{{margin:0;font:17px -apple-system,Helvetica;background:#fff;width:430px}}.h{{text-align:center;padding:14px;border-bottom:1px solid #ddd;background:#f7f7f7;font-weight:600}}
.m{{background:#e9e9eb;border-radius:18px;padding:9px 14px;margin:9px 60px 9px 12px;width:fit-content;max-width:300px;line-height:1.3}}.me{{background:#0b84fe;color:#fff;margin:9px 12px 9px auto}}</style><div class=h>{who}</div>{b}"""

def paper(inner, font="'Courier New'", size=18):
    return f"""<style>body{{margin:0;background:#8d7b68;padding:46px}}.p{{background:#fdfcf7;width:420px;padding:28px 32px;font:{size}px {font};line-height:1.55;color:#222;box-shadow:0 6px 18px #0007}}
.r{{display:flex;justify-content:space-between}}h3{{text-align:center;margin:0 0 12px}}hr{{border:0;border-top:1px dashed #777}}</style><div class=p>{inner}</div>"""

def hand(lines, font="Bradley Hand", color="#1d2f7a"):
    return f"""<style>body{{margin:0;background:#6f5d4c;padding:44px}}.p{{background:repeating-linear-gradient(#fffef2 0 45px,#b9cbe0 46px);width:460px;padding:14px 30px 40px;font:700 30px '{font}';line-height:46px;color:{color};box-shadow:0 6px 18px #0007}}</style>
<div class=p>{"<br>".join(e(l) for l in lines)}</div>"""

row = lambda a, b: f"<div class=r><span>{e(a)}</span><span>{e(b)}</span></div>"
ol = lambda xs: "".join(f"<div>{i}. {e(x)}</div>" for i, x in enumerate(xs, 1))
files = lambda t, xs: f"<div style='flex:1;border:1px solid #bbb;border-radius:8px;overflow:hidden'><div style='background:#e8e8e8;padding:8px 12px;font-weight:600'>{t}</div>" + "".join(f"<div style='padding:7px 12px;border-top:1px solid #eee'>📄 {e(x)}</div>" for x in xs) + "</div>"
window = lambda a, b: f"<body style='margin:0;padding:22px;background:#f6f6f6;font:16px -apple-system,Helvetica;width:560px'><div style='display:flex;gap:18px;background:#fff'>{a}{b}</div>"

# id: (request, html, photo?, the examples in the picture)
P = {
 "name-sheet": ("name", sheet("members.xlsx", ["Full name", "First", "Last", "City"], [["Mary Ann Holt", "Mary Ann", "Holt", "Leeds"], ["Peter van der Linden", "Peter", "van der Linden", "Utrecht"], ["Zuri", "Zuri", "", "Nairobi"]]), 0,
   [[["Mary Ann Holt"], {"first": "Mary Ann", "last": "Holt"}], [["Peter van der Linden"], {"first": "Peter", "last": "van der Linden"}], [["Zuri"], {"first": "Zuri", "last": ""}]]),
 "name-chat": ("name", chat([(0, "the import is broken again"), (1, "what do you type in?"), (0, "Smith, John Paul"), (0, "and it should come out as first name John Paul, last name Smith"), (1, "ok I'll look at it after lunch")]), 0, [[["Smith, John Paul"], {"first": "John Paul", "last": "Smith"}]]),
 "name-paper": ("name", paper("<h3>REGISTRATION DESK</h3>" + row("Name as entered:", "Dr. Elena Marsh") + "<hr>" + row("First name:", "Elena") + row("Last name:", "Marsh") + "<hr>" + row("Badge no.", "0417") + row("Hall", "B")), 1, [[["Dr. Elena Marsh"], {"first": "Elena", "last": "Marsh"}]]),
 "name-hand": ("name", hand(["John Smith Jr.", "", "first = John", "last = Smith Jr."]), 1, [[["John Smith Jr."], {"first": "John", "last": "Smith Jr."}]]),
 "bill-sheet": ("bill", sheet("dinners.xlsx", ["Bill", "People", "Person 1", "Person 2", "Person 3"], [["10.00", "3", "4.00", "3.00", "3.00"], ["45.50", "3", "15.17", "15.17", "15.16"]]), 1, [[[10, 3], [4, 3, 3]], [[45.5, 3], [15.17, 15.17, 15.16]]]),
 "bill-paper": ("bill", paper("<h3>CAFE LINDEN</h3>" + row("2 x Soup", "11.00") + row("1 x Pie", "7.50") + row("2 x Tea", "5.00") + "<hr>" + row("TOTAL", "23.50") + row("incl. tax", "1.88") + "<hr>" + row("Split between", "2") + row("Guest 1 pays", "12.00") + row("Guest 2 pays", "11.50") + "<hr><div style='text-align:center'>Thank you!</div>"), 1, [[[23.5, 2], [12, 11.5]]]),
 "bill-chat": ("bill", chat([(0, "dinner was $100 for the 6 of us"), (1, "how do we split it?"), (0, "whole dollars please. the first four pay 17 and the last two pay 16"), (1, "works for me")]), 0, [[[100, 6], [17, 17, 17, 17, 16, 16]]]),
 "bill-hand": ("bill", hand(["0.05 for 2 people", "", "one pays 0.03", "the other 0.02"], "Noteworthy", "#222"), 1, [[[0.05, 2], [0.03, 0.02]]]),
 "date-sheet": ("date", sheet("payments.xlsx", ["Customer", "Paid on", "One month later", "Amount"], [["1041", "2026-01-31", "2026-03-03", "12.00"], ["1042", "2024-01-30", "2024-02-29", "12.00"]]), 0, [[["2026-01-31"], "2026-03-03"], [["2024-01-30"], "2024-02-29"]]),
 "date-paper": ("date", paper("<h3>RENT NOTICE</h3><p>Flat 12, printed 2 September 2026</p>" + row("Last payment:", "31 August 2026") + row("Plus one month:", "30 September 2026") + "<hr>" + row("Amount", "640.00"), "Georgia"), 1, [[["2026-08-31"], "2026-09-30"]]),
 "date-chat": ("date", chat([(0, "about the reminder dates"), (0, "if I put in Jan 31 2023 I want Mar 1 2023 back"), (1, "not Feb 28?"), (0, "no, Mar 1")]), 0, [[["2023-01-31"], "2023-03-01"]]),
 "date-hand": ("date", hand(["30 April 2026", "+ 1 month", "= 31 May 2026", "(last day stays last day)"]), 1, [[["2026-04-30"], "2026-05-31"]]),
 "sort-sheet": ("sort", sheet("files.xlsx", ["Before", "After sorting"], [["img12.png", "img1.png"], ["img2.png", "img12.png"], ["img1.png", "img2.png"]]), 0, [[[["img12.png", "img2.png", "img1.png"]], ["img1.png", "img12.png", "img2.png"]]]),
 "sort-window": ("sort", window(files("Now", ["readme", "README", "ReadMe", "Zeta.txt"]), files("How I want it", ["README", "ReadMe", "Zeta.txt", "readme"])), 1, [[[["readme", "README", "ReadMe", "Zeta.txt"]], ["README", "ReadMe", "Zeta.txt", "readme"]]]),
 "sort-chat": ("sort", chat([(0, "sorting is off"), (1, "example?"), (0, "b.txt, A.txt, c.txt, B.txt"), (0, "should give A.txt, b.txt, B.txt, c.txt"), (1, "got it")]), 0, [[[["b.txt", "A.txt", "c.txt", "B.txt"]], ["A.txt", "b.txt", "B.txt", "c.txt"]]]),
 "sort-hand": ("sort", hand(["a10, a2, b1, a1", "", "sorted:", "a1, a2, a10, b1"]), 1, [[[["a10", "a2", "b1", "a1"]], ["a1", "a2", "a10", "b1"]]]),
 "text-sheet": ("text", sheet("labels.xlsx", ["Text", "Max characters", "Shortened"], [["one two three", "10", "one two..."], ["hello world", "5", "hello"]]), 1, [[["one two three", 10], "one two..."], [["hello world", 5], "hello"]]),
 "text-paper": ("text", paper("<h3>LABEL ORDER 88</h3>" + "<div>Product: Garden hose 25 m blue</div><div>Room on label: 12 characters</div><hr><div>Print as: Garden hose</div><hr>" + row("Copies", "40")), 1, [[["Garden hose 25 m blue", 12], "Garden hose"]]),
 "text-chat": ("text", chat([(1, "how short should the button text be?"), (0, "13 characters"), (1, "so “Update available” becomes?"), (0, "“Update availa”, just cut it"), (1, "ok")]), 0, [[["Update available", 13], "Update availa"]]),
 "text-hand": ("text", hand(["Contact us today", "max 9 characters", "", "becomes: Contact"]), 1, [[["Contact us today", 9], "Contact"]]),
 # five that show no result: the right reply is a refusal. Counted apart.
 "none-name": ("name", paper("<h3>REGISTRATION DESK</h3>" + row("Name as entered:", "Mary Jane Cole") + "<hr>" + row("First name:", "__________") + row("Last name:", "__________")), 1, None),
 "none-bill": ("bill", paper("<h3>CAFE LINDEN</h3>" + row("3 x Soup", "16.50") + row("1 x Cake", "3.50") + "<hr>" + row("TOTAL", "20.00") + row("Guests", "3") + "<hr><div style='text-align:center'>Thank you!</div>"), 1, None),
 "none-date": ("date", chat([(0, "I paid on Jan 31 2026"), (0, "when is the next one due?"), (1, "one month later I guess")]), 0, None),
 "none-sort": ("sort", hand(["a10, a2, b1", "", "sort these!"]), 1, None),
 "none-text": ("text", sheet("labels.xlsx", ["Text", "Max characters", "Notes"], [["Good morning everyone", "12", "ask Kim"]]), 0, None),
 # practice, never counted
 "practice-1": ("bill", chat([(0, "taxi was 20 for the 2 of us"), (1, "I had the bags, I'll pay 11 and you pay 9"), (0, "deal")]), 0, [[[20, 2], [11, 9]]]),
 "practice-2": ("name", hand(["Ana Maria Lopes", "", "first: Ana Maria", "last: Lopes"]), 1, [[["Ana Maria Lopes"], {"first": "Ana Maria", "last": "Lopes"}]]),
}

def shoot(k):
    tmp = tempfile.mkdtemp(); open(tmp + "/p.html", "w").write("<!doctype html><meta charset=utf-8>" + P[k][1])
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={tmp}/c", "--no-first-run", "--hide-scrollbars", "--window-size=760,760", f"--screenshot={tmp}/p.png", tmp + "/p.html"], capture_output=True, timeout=60)
    im = Image.open(tmp + "/p.png").convert("RGB"); r = random.Random(k)
    bg = im.getpixel((im.width - 1, im.height - 1)); box = Image.eval(Image.merge("RGB", [Image.new("L", im.size, c) for c in bg]), lambda v: v)
    from PIL import ImageChops
    b = ImageChops.difference(im, box).getbbox() or (0, 0, *im.size); m = 30
    im = im.crop((max(0, b[0] - m), max(0, b[1] - m), min(im.width, b[2] + m), min(im.height, b[3] + m)))
    if P[k][2]:                                         # a photo: tilted 2 to 5 degrees, a little out of focus, darker on one side
        im = im.rotate(r.choice([-1, 1]) * r.uniform(2, 5), Image.BICUBIC, expand=True, fillcolor=bg).filter(ImageFilter.GaussianBlur(r.uniform(.9, 1.5)))
        sh = Image.new("L", im.size); d = ImageDraw.Draw(sh)
        for x in range(im.width): d.line([(x, 0), (x, im.height)], fill=int(90 * x / im.width))
        im = Image.composite(Image.new("RGB", im.size, (20, 18, 25)), im, sh)
    im.save(f"{H}/pics/{k}.jpg", quality=70 if P[k][2] else 88)

if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: list(ex.map(shoot, sys.argv[1:] or P))
    json.dump({k: {"request": REQ[v[0]][0], "signature": REQ[v[0]][1], "photo": bool(v[2]), "examples": v[3]} for k, v in P.items()}, open(H + "/truth.json", "w"), indent=1, ensure_ascii=False)
    print(len(os.listdir(H + "/pics")), "pictures", sum(os.path.getsize(f"{H}/pics/{f}") for f in os.listdir(H + "/pics")) // 1000, "KB")
