def kumba_on_rohkem(osalejad):
    poiste_arv = 0
    tüdrukute_arv = 0
    
    # Kasutame for-tsüklit järjendi läbimiseks
    for sugu in osalejad:
        if sugu == "poiss":
            poiste_arv += 1
        elif sugu == "tüdruk":
            tüdrukute_arv += 1
            
    # Tagastame väärtuse vastavalt tingimustele
    if poiste_arv > tüdrukute_arv:
        return 1
    elif poiste_arv < tüdrukute_arv:
        return -1
    else:
        return 0

# --- PÕHIPROGRAMM ---

# Küsime kasutajalt sisendit (tantsijate sood tühikutega eraldatuna)
sisend = input("Sisestage tantsurühmas osalejate sugu: ")

# Muudame sisestatud sõne järjendiks (tühikute koha pealt pooleks)
tantsijad = sisend.split()

# Kutsume välja funktsiooni ja salvestame tulemuse muutujasse
tulemus = kumba_on_rohkem(tantsijad)

# Väljastame vastuse vastavalt funktsiooni tagastatud täisarvule
if tulemus == 1:
    print("Tantsurühmas on poisse rohkem")
elif tulemus == -1:
    print("Tantsurühmas on tüdrukuid rohkem")
else:
    print("Tantsurühmas on poisse ja tüdrukuid võrdselt")