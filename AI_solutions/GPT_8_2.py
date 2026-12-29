failinimi = input("Sisesta faili nimi: ")
zanr = input("Sisesta žanr: ").strip().lower()
ajavahemik = input("Sisesta ajavahemik: ").strip()

algusaasta = None
loppaasta = None

if ajavahemik:
    if "-" in ajavahemik:
        osad = ajavahemik.split("-")
        algusaasta = int(osad[0])
        loppaasta = int(osad[1])
    else:
        algusaasta = int(ajavahemik)
        loppaasta = int(ajavahemik)

with open(failinimi, encoding="utf-8") as fail:
    for rida in fail:
        rida = rida.strip()

        if not rida:
            continue

        osad = rida.split(",")

        pealkiri = osad[0].strip()
        plaadi_zanr = osad[1].strip().lower()
        aasta = int(osad[2].strip())

        sobib = True

        if zanr and plaadi_zanr != zanr:
            sobib = False

        if algusaasta is not None:
            if not (algusaasta <= aasta <= loppaasta):
                sobib = False

        if sobib:
            print(pealkiri)