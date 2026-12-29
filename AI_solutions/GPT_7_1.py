def kumba_on_rohkem(osalejad):
    poisid = 0
    tydrukud = 0

    for sugu in osalejad:
        if sugu == "poiss":
            poisid += 1
        elif sugu == "tüdruk":
            tydrukud += 1

    if poisid > tydrukud:
        return 1
    elif poisid == tydrukud:
        return 0
    else:
        return -1


# Põhiprogramm
sisend = input("Sisestage tantsurühmas osalejate sugu: ")
osalejad = sisend.split()

tulemus = kumba_on_rohkem(osalejad)

if tulemus == 1:
    print("Tantsurühmas on poisse rohkem")
elif tulemus == -1:
    print("Tantsurühmas on tüdrukuid rohkem")
else:
    print("Tantsurühmas on poisse ja tüdrukuid võrdselt")