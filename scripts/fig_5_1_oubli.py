
import numpy as np
import matplotlib.pyplot as plt
from sknetwork.data import erdos_renyi

from commun import GRAINE, fichier
from rumeur_reseau.dynamique import simuler_oubli

np.random.seed(GRAINE)

n = 100
p = 4                 
p_transmission = 0.3
p_saturation = 0.2
pas_max = 200
nb_simulations = 200
seuil = 50              
p_oubli = [0.0, 0.1, 0.3]
couleur = ["tab:blue", "tab:orange", "tab:red"]


def trajectoires(A, p_oubli):
    gardees, tailles, tronquees = [], [], 0
    for _ in range(nb_simulations):
        entendus, pas, eteint, _, trace = simuler_oubli(
            A,
            p_transmission=p_transmission,
            p_saturation=p_saturation,
            p_oubli=p_oubli,
            source=None,
            pas_max=pas_max,
            trace=True,
        )
        tailles.append(entendus)
        if not eteint:
            tronquees += 1
        if entendus < seuil:           
            continue
        liste = np.zeros(pas_max + 1)   
        liste[:len(trace)] = (trace == 1).sum(axis=1)
        gardees.append(liste)

    tailles = np.array(tailles)
    extinction = 100 * (tailles < seuil).mean()
    taille = tailles[tailles >= seuil].mean() if (tailles >= seuil).any() else 0
    tronquees = 100 * tronquees / nb_simulations
    nb_gardees = len(gardees)
    estimateur_var = np.sum((gardees - np.mean(gardees, axis=0)) ** 2, axis=0) / (len(gardees) - 1)
    demi = 1.96 * np.sqrt(estimateur_var / len(gardees))
    return np.mean(gardees, axis=0), extinction, taille, tronquees, nb_gardees, demi



A = erdos_renyi(n, p / n)
fig, ax = plt.subplots(figsize=(6, 4))
for p_oubli, couleur in zip(p_oubli, couleur):
    moyenne, extinction, taille, tronquees, nb_gardees, demi = trajectoires(A, p_oubli)
    print(f"proba oubli : {p_oubli}")
    print(f"extinction: {extinction} %")
    print(f"taille finale moyenne : {taille}")
    print(f"troncature : {tronquees} %")
    print(f"nb de trajectoires gardées : {nb_gardees}")
    print(f"demi largeur maximum : {demi.max()}")
    print(f"demi largeur pas: {demi.argmax()}")
    ax.plot(moyenne, color=couleur, label=f"$p_{{\\mathrm{{oubli}}}} = {p_oubli}$".replace(".", "{,}"))

ax.set_xlabel("pas")
ax.set_ylabel("nombre moyen de propagateurs")
ax.set_xlim(0, pas_max)
ax.legend()
fig.savefig(fichier("5_1_oubli_propagateurs.pdf"), bbox_inches="tight")
plt.close(fig)
