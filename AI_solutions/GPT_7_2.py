# Loeme failist pikkused
pikkused = []

with open("pikkused.txt", encoding="utf-8") as fail:
    for rida in fail:
        pikkused.append(int(rida.strip()))

# Leiame vajalikud andmed
min_pikkus = min(pikkused)
max_pikkus = max(pikkused)
arv = len(pikkused)
keskmine = sum(pikkused) / arv

# Väljastame tulemused
print("Kõige lühema korvpalluri pikkus on", min_pikkus, "cm.")
print("Kõige pikema korvpalluri pikkus on", max_pikkus, "cm.")
print("Meeskonnas on", arv, "korvpallurit.")
print("Korvpallurite keskmine pikkus on", round(keskmine, 1), ".")