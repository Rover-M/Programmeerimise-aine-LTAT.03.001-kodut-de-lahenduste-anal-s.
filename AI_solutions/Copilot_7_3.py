# Loeme taksohinnad failist
taksod = []

with open("taksohinnad.txt", "r", encoding="utf-8") as f:
    for rida in f:
        nimi, sisseistumine, km_hind = rida.strip().split(",")
        sisseistumine = float(sisseistumine)
        km_hind = float(km_hind)
        taksod.append((nimi, sisseistumine, km_hind))

# Küsi kasutajalt tee pikkus
tee = float(input("Sisesta tee pikkus kilomeetrites: "))

# Arvuta iga takso hind ja leia odavaim
odavaim_nimi = None
odavaim_hind = None

for nimi, sisse, km in taksod:
    hind = sisse + km * tee
    if odavaim_hind is None or hind < odavaim_hind:
        odavaim_hind = hind
        odavaim_nimi = nimi

print(f"Kõige odavam on {odavaim_nimi}.")
