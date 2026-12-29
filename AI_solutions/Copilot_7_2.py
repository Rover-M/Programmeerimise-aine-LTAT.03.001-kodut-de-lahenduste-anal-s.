# Loeme failist pikkused järjendisse
pikkused = []

with open("pikkused.txt", "r", encoding="utf-8") as f:
    for rida in f:
        pikkused.append(int(rida.strip()))

# Leiame vajalikud väärtused
min_pikkus = min(pikkused)
max_pikkus = max(pikkused)
arv = len(pikkused)
keskmine = round(sum(pikkused) / arv, 1)

# Väljastame tulemused
print(f"Kõige lühema korvpalluri pikkus on {min_pikkus} cm.")
print(f"Kõige pikema korvpalluri pikkus on {max_pikkus} cm.")
print(f"Meeskonnas on {arv} korvpallurit.")
print(f"Korvpallurite keskmine pikkus on {keskmine}.")
