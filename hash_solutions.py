#vytiskne se jen hlavni klic a delky znaku

#navod na hashovani:
#1. vyber si, co se ukaze po splneni sifry a zapis ho do "solutions"
#1.5 pouzij hash_text (s false?) na reseni sifry
#2 script ti vytiskne dve veci, prvn prekopiruj do korespondujiho indexu v solutions v unhash_text, druhe do lengths ve stejne funkci
#2.5 zapis hash_text (s true) na reseni sifry do solutions v evaluate_answer

solutions = "Vyhral jsi" #neni uplne solutions, ale prize text; z tohoto bude binarka
cypher_solutions = "0010101001101000001010010110000110000110100010101"  # = kod v hashi (s false)

arr = cypher_solutions.split()
sol = list(solutions)

new_sol = [] 

for s in sol:
    temp = str(bin(ord(s)))
    new_sol.append(temp[2:])

#print("".join(new_sol))
lengths: list[int] = []

for s in new_sol:
    lengths.append(len(s)) #mame delky

solbin = "".join(new_sol)
key = []

for i in range(0,max(len(cypher_solutions),len(solbin))):
    A = 0 if(i>=len(solbin)) else  int(solbin[i])
    B = 0 if(i>=len(cypher_solutions)) else int(cypher_solutions[i])
    key.append(str((A+B)%2))

print("".join(key))
print(lengths)

