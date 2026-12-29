def kumba_on_rohkem(osalejad):
    poisse = 0
    tudrukuid = 0

    for sugu in osalejad:
        if sugu == "poiss":
            poisse += 1
        elif sugu == "tüdruk":
            tudrukuid += 1

    if poisse > tudrukuid:
        return 1
    elif poisse == tudrukuid:
        return 0
    else:
        return -1


sisend = input("Sisestage tantsurühmas osalejate sugu: ")

osalejad = [sugu.strip() for sugu in sisend.split()]

tulemus = kumba_on_rohkem(osalejad)

teade = lambda x: (
    "Tantsurühmas on poisse rohkem" if x == 1
    else "Tantsurühmas on poisse ja tüdrukuid võrdselt" if x == 0
    else "Tantsurühmas on tüdrukuid rohkem"
)

print(teade(tulemus))