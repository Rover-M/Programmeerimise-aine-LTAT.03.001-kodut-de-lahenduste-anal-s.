# Avame faili lugemiseks
fail = open("pikkused.txt", encoding="UTF-8")

# Loome tühja järjendi pikkuste hoidmiseks
pikkused = []

# Loeme failist read ja lisame pikkused arvudena järjendisse
for rida in fail:
    # strip() eemaldab rea lõpust reavahetuse ja int() muudab teksti täisarvuks
    pikkused.append(int(rida.strip()))

# Sulgeme faili
fail.close()

# Teostame vajalikud arvutused
# min() leiab vähima, max() suurima ja len() elementide arvu
lyhim = min(pikkused)
pikim = max(pikkused)
arv = len(pikkused)

# Keskmise arvutamine: summa jagatud koguarvuga
# round(arv, 1) ümardab tulemuse ühe kohani pärast koma
keskmine = round(sum(pikkused) / arv, 1)

# Väljastame tulemused ekraanile vastavalt näidisele
print("Kõige lühema korvpalluri pikkus on " + str(lyhim) + " cm.")
print("Kõige pikema korvpalluri pikkus on " + str(pikim) + " cm.")
print("Meeskonnas on " + str(arv) + " korvpallurit.")
print("Korvpallurite keskmine pikkus on " + str(keskmine))