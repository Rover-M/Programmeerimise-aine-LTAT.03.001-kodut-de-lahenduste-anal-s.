def main():
    failinimi = input("Sisesta faili nimi: ")
    otsitav_zanr = input("Sisesta žanr: ").strip().lower()
    ajavahemik = input("Sisesta ajavahemik: ").strip()

    try:
        with open(failinimi, encoding="UTF-8") as fail:
            for rida in fail:
                # Eemaldame realt reavahetuse ja jagame komade alusel osadeks
                # Kasutame strip(), et eemaldada tühikud andmete ümber
                osad = [osa.strip() for osa in rida.split(",")]
                
                # Kontrollime, et real oleks vähemalt 3 elementi (pealkiri, žanr, aasta)
                if len(osad) < 3:
                    continue
                
                pealkiri = osad[0]
                zanr = osad[1]
                aasta = int(osad[2])

                # 1. Žanri kontroll
                # Kui otsitav žanr on tühi, sobivad kõik. Muul juhul võrdleme väiketähtedega.
                zanr_sobib = (otsitav_zanr == "" or otsitav_zanr == zanr.lower())

                # 2. Ajavahemiku kontroll
                aasta_sobib = True
                if ajavahemik != "":
                    if "-" in ajavahemik:
                        # Kui on vahemik (nt 1970-1975)
                        algus, lopp = map(int, ajavahemik.split("-"))
                        aasta_sobib = (algus <= aasta <= lopp)
                    else:
                        # Kui on sisestatud vaid üks konkreetne aasta
                        aasta_sobib = (aasta == int(ajavahemik))

                # Kui mõlemad tingimused on täidetud, väljastame pealkirja
                if zanr_sobib and aasta_sobib:
                    print(pealkiri)
                    
    except FileNotFoundError:
        print(f"Viga: Faili nimega '{failinimi}' ei leitud.")

if __name__ == "__main__":
    main()