import glob, os

found = []
for p in glob.glob('/home/replay/books/**/*', recursive=True):
    if '1m' in p or 'price' in p:
        found.append(p)
print("Books 1m/price:", found[:10])

found_all = []
for root, dirs, files in os.walk('/home/replay'):
    for d in dirs:
        if 'price' in d.lower():
            found_all.append(os.path.join(root, d))
print("Dirs with price in replay:", found_all)
