kaugus = float(input("Sisesta tee pikkus kilomeetrites: "))

odavaim_nimi = None
odavaim_hind = None

with open("taksohinnad.txt", encoding="utf-8") as fail:
    for rida in fail:
        rida = rida.strip()
        if rida:
            osad = rida.split(",")
            nimi = osad[0]
            sisse = float(osad[1])
            km_hind = float(osad[2])

            hind = sisse + km_hind * kaugus

            if odavaim_hind is None or hind < odavaim_hind:
                odavaim_hind = hind
                odavaim_nimi = nimi

print("Kõige odavam on", odavaim_nimi + ".")