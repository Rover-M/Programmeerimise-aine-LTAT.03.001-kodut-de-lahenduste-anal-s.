def kumba_on_rohkem(osalejad):
    poisid = 0
    tudrukud = 0

    for inimene in osalejad:
        if inimene == "poiss":
            poisid += 1
        elif inimene == "tüdruk":
            tudrukud += 1

    if poisid > tudrukud:
        return 1
    elif poisid == tudrukud:
        return 0
    else:
        return -1


# Põhiprogramm
sugu_sisend = input("Sisestage tantsurühmas osalejate sugu: ")
osalejad = sugu_sisend.split()

tulemus = kumba_on_rohkem(osalejad)

if tulemus == 1:
    print("Tantsurühmas on poisse rohkem")
elif tulemus == 0:
    print("Tantsurühmas on poisse ja tüdrukuid võrdselt")
else:
    print("Tantsurühmas on tüdrukuid rohkem")
