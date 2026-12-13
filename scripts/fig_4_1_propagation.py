
import numpy as np
from sknetwork.data import erdos_renyi, linear_graph
from sknetwork.embedding import Spring
from sknetwork.visualization import visualize_graph

from commun import COULEURS, GRAINE, dossier, fichier
from rumeur_reseau.dynamique import simuler

import matplotlib.pyplot as plt

np.random.seed(GRAINE)

n_image = 30       
n_courbe = 100      
p = 4         
p_transmission = 0.6
p_saturation = 0.2
pas_max = 100


def sequence(A, nom):
    d = dossier(nom)
    positions = Spring().fit_transform(A)
    entendus, pas, eteint, etats, trace = simuler(
        A,
        p_transmission=p_transmission,
        p_saturation=p_saturation,
        source=None,
        pas_max=pas_max,
        trace=True,
    )
    for i, etat in enumerate(trace):
        image = visualize_graph(
            A,
            position=positions,
            labels=etat.astype(int),
            label_colors=COULEURS[:3],
            node_size=7,
            width=650,
            height=450,
        )
        
        chemin = d / f"pas_{i}.svg"
        chemin.write_text(image)
    return pas, entendus


def courbe(A, nom, seuil=None):
    propagateurs = []
    for k in range(200):
        nb_entendus, pas, eteint, etats, trace = simuler(
            A,
            p_transmission=p_transmission,
            p_saturation=p_saturation,
            source=None,
            pas_max=pas_max,
            trace=True,
        )
        if seuil is not None and nb_entendus < seuil:  
            continue
        liste = np.zeros(pas_max + 1)
        liste[:len(trace)] = (trace == 1).sum(axis=1)
        propagateurs.append(liste)
    moyenne = np.mean(propagateurs, axis=0)
    estimateur_var = np.sum((propagateurs - moyenne) ** 2, axis=0) / (len(propagateurs) - 1)
    demi = 1.96 * np.sqrt(estimateur_var / len(propagateurs))
    print(f"{len(propagateurs)} traj retenues")
    print(f"demi largeur maximum : {demi.max()}")
    print(f"demi largeur pas: {demi.argmax()}")
    print(f"pic {moyenne.max()}")
    print(f"pas du pic {moyenne.argmax()}")
    return moyenne, moyenne - demi, moyenne + demi
    


def K_McKendrick(A, nom):
    n = A.shape[0]
    d = (n-1)*4/n       
    x, y = 1 - 1 / n, 1 / n               
    ys = [y]
    for i in range(pas_max):
        x_suiv = x * (1 - p_transmission * y) ** d
        x, y = x_suiv, y * (1 - p_saturation) + (x - x_suiv)
        ys.append(y)
    return n * np.array(ys)


def panneau(moyenne, theorie, demi1, demi2, couleur, chemin, couleur2):
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(moyenne, color=couleur, label="simulation")
    ax.fill_between(range(len(moyenne)), demi1, demi2, color=couleur, alpha=0.4)
    ax.plot(theorie, color=couleur2, alpha = 0.45, linestyle="--", label="théorie")
    ax.set_xlabel("pas")
    ax.set_xlim(0, 50)
    ax.set_ylabel("nombre moyen de propagateurs")
    ax.legend()
    fig.savefig(fichier(chemin))
    plt.close(fig)




sequence(erdos_renyi(n_image, p / n_image), "4_1_propagation_er")
sequence(linear_graph(n_image), "4_1_propagation_ligne")

A_er = erdos_renyi(n_courbe, p / n_courbe)
A_ligne = linear_graph(n_courbe)

moyenne_er = courbe(A_er, "Erdos-Renyi", seuil=50)[0]
moyenne_ligne = courbe(A_ligne, "Ligne")[0]
demi1_er, demi2_er = courbe(A_er, "Erdos-Renyi", seuil=50)[1:]
demi1_ligne, demi2_ligne = courbe(A_ligne, "Ligne")[1:]
theorie_er = K_McKendrick(A_er, "Erdos-Renyi")
theorie_ligne = K_McKendrick(A_ligne, "Ligne")

panneau(moyenne_er, theorie_er, demi1_er, demi2_er,
            "tab:red", "4_1_courbe_er.pdf", "tab:red")
panneau(moyenne_ligne, theorie_ligne, demi1_ligne, demi2_ligne,
            "tab:blue", "4_1_courbe_ligne.pdf", "tab:blue")

print(f"pic theorie : Erdos-Renyi {theorie_er.max()}, ligne {theorie_ligne.max()}")