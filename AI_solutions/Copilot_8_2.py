# Küsi faili nimi
failinimi = input("Sisesta faili nimi: ")

# Loeme vinüülid järjendisse
vinylid = []

with open(failinimi, "r", encoding="utf-8") as f:
    for rida in f:
        rida = rida.strip().rstrip(",")
        if rida:
            # Näide: "The Beatles - Let It Be, Rock, 1970"
            osa1, zanr, aasta = rida.split(",")
            pealkiri = osa1.strip()
            zanr = zanr.strip().lower()
            aasta = int(aasta.strip())
            vinylid.append([pealkiri, zanr, aasta])

# Küsi žanr ja ajavahemik
sis_zanr = input("Sisesta žanr: ").strip().lower()
sis_aeg = input("Sisesta ajavahemik: ").strip()

# Töötleme ajavahemiku
alg_aasta = None
lopp_aasta = None

if sis_aeg:
    if "-" in sis_aeg:
        alg_aasta, lopp_aasta = sis_aeg.split("-")
        alg_aasta = int(alg_aasta)
        lopp_aasta = int(lopp_aasta)
    else:
        # Üksik aasta
        alg_aasta = lopp_aasta = int(sis_aeg)

# Filtreerime plaadid
tulemused = []

for pealkiri, zanr, aasta in vinylid:
    sobib = True

    # Žanri filter
    if sis_zanr and sis_zanr != zanr:
        sobib = False

    # Aasta / ajavahemiku filter
    if alg_aasta is not None:
        if not (alg_aasta <= aasta <= lopp_aasta):
            sobib = False

    if sobib:
        tulemused.append(pealkiri)

# Väljastame tulemused
for t in tulemused:
    print(t)

if not tulemused:
    print("Ühtegi sobivat plaati ei leitud.")
