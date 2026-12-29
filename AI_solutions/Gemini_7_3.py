# Küsime kasutajalt tee pikkuse ja muudame selle ujukomaarvuks
tee_pikkus = float(input("Sisesta tee pikkus kilomeetrites: "))

# Avame faili lugemiseks
fail = open("taksohinnad.txt", encoding="UTF-8")

# Algväärtustame muutujad odavaima takso leidmiseks
odavaim_hind = None
odavaim_nimi = ""

for rida in fail:
    # Eemaldame reavahetuse ja jagame rea komade kohalt osadeks
    osad = rida.strip().split(",")
    
    # Kui rida on tühi või vigane, liigume edasi
    if len(osad) < 3:
        continue
        
    nimi = osad[0]
    sisseistumise_tasu = float(osad[1])
    kilomeetri_tasu = float(osad[2])
    
    # Arvutame konkreetse takso maksumuse
    hind = sisseistumise_tasu + tee_pikkus * kilomeetri_tasu
    
    # Kontrollime, kas see on senistest kõige odavam
    # Esimene takso salvestatakse alati (kuna odavaim_hind on None)
    if odavaim_hind is None or hind < odavaim_hind:
        odavaim_hind = hind
        odavaim_nimi = nimi

fail.close()

# Väljastame tulemuse
if odavaim_nimi != "":
    print("Kõige odavam on " + odavaim_nimi + ".")
else:
    print("Taksosid ei leitud.")