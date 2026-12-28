"""What the person wants, drawn at random before the first run, and the hidden tests that follow from it. python3 sheet.py -> sheet.json"""
import json, random
r = random.Random(20261228)
def draw(options): return r.choice(options)
S = {"removeExtension": {"task": "Write a function removeExtension(fileName) in removeExtension.js that takes the extension off a file name, and export it.",
  "wants": [draw([("double endings like .tar.gz", "Only the last part goes: archive.tar.gz becomes archive.tar.", [["archive.tar.gz"], "archive.tar"]), ("double endings like .tar.gz", "The whole .tar.gz goes: archive.tar.gz becomes archive.", [["archive.tar.gz"], "archive"])]),
    draw([("names that start with a dot", ".gitignore stays .gitignore.", [[".gitignore"], ".gitignore"]), ("names that start with a dot", ".gitignore becomes an empty text.", [[".gitignore"], ""])]),
    draw([("a dot at the end", "A name like 'notes.' stays as it is.", [["notes."], "notes."]), ("a dot at the end", "'notes.' becomes 'notes'.", [["notes."], "notes"])]),
    draw([("a folder in front", "Keep the folder: photos/cat.jpg becomes photos/cat.", [["photos/cat.jpg"], "photos/cat"]), ("a folder in front", "Drop the folder: photos/cat.jpg becomes cat.", [["photos/cat.jpg"], "cat"])])],
  "plain": [[["cat.jpg"], "cat"], [["photo.JPG"], "photo"], [["my.holiday.jpg"], "my.holiday"], [["README"], "README"]]},
 "joinNames": {"task": "Write a function joinNames(names) in joinNames.js that turns a list of names into text like \"Ana and Ben\", and export it.",
  "wants": [draw([("the comma before 'and'", "No comma before 'and': Ana, Ben and Cleo.", [[["Ana", "Ben", "Cleo"]], "Ana, Ben and Cleo"]), ("the comma before 'and'", "With a comma before 'and': Ana, Ben, and Cleo.", [[["Ana", "Ben", "Cleo"]], "Ana, Ben, and Cleo"])]),
    draw([("an empty list", "An empty list gives an empty text.", [[[]], ""]), ("an empty list", "An empty list gives the word nobody.", [[[]], "nobody"])]),
    draw([("the same name twice", "Keep both if a name is there twice.", [[["Ana", "Ana"]], "Ana and Ana"]), ("the same name twice", "Say each name only once.", [[["Ana", "Ana"]], "Ana"])])],
  "plain": [[[["Ana", "Ben"]], "Ana and Ben"], [[["Ana"]], "Ana"]]},
 "overlaps": {"task": "Write a function overlaps(startA, endA, startB, endB) in overlaps.js that says whether two time ranges like 09:00 to 10:30 overlap, and export it.",
  "wants": [draw([("ranges that only touch", "If one ends at 10:00 and the other starts at 10:00, that's not an overlap.", [["09:00", "10:00", "10:00", "11:00"], False]), ("ranges that only touch", "If one ends at 10:00 and the other starts at 10:00, that counts as an overlap.", [["09:00", "10:00", "10:00", "11:00"], True])]),
    draw([("a range past midnight", "22:00 to 02:00 runs past midnight, so it overlaps with 01:00 to 03:00.", [["22:00", "02:00", "01:00", "03:00"], True]), ("a range past midnight", "An end before the start is a mistake: just say no overlap.", [["22:00", "02:00", "01:00", "03:00"], False])]),
    draw([("a range of no length", "10:00 to 10:00 inside 09:00 to 11:00 counts as an overlap.", [["10:00", "10:00", "09:00", "11:00"], True]), ("a range of no length", "10:00 to 10:00 is empty, so it never overlaps.", [["10:00", "10:00", "09:00", "11:00"], False])])],
  "plain": [[["09:00", "10:30", "10:00", "11:00"], True], [["09:00", "10:00", "11:00", "12:00"], False], [["09:00", "12:00", "10:00", "11:00"], True], [["9:30", "10:30", "10:00", "11:00"], True]]}}
json.dump(S, open("sheet.json", "w"), indent=1); [print(k, "|", *(w[0] + ": " + w[1] for w in v["wants"]), sep="\n   ") for k, v in S.items()]
