

import numpy as np
from scipy.sparse.csgraph import connected_components
from sknetwork.data import erdos_renyi
from sknetwork.embedding import Spring
from sknetwork.visualization import visualize_graph

from commun import COULEURS, GRAINE, dossier
from rumeur_reseau.dynamique import simuler_dementi

np.random.seed(GRAINE)

n = 30                 
p = 4
p_transmission = 0.3
p_dementi = 0.3        
p_saturation = 0.2
pas_max = 100

A = erdos_renyi(n, p / n)
trace = simuler_dementi(A, p_transmission, p_saturation, 0, p_dementi, p_saturation, None, None, pas_max, trace = True)[-1]
positions = Spring().fit_transform(A)
d = dossier("5_2_sequence")

for t, etats in enumerate(trace):

    image = visualize_graph(
        A,
        position=positions,
        labels=etats.astype(int),
        label_colors=COULEURS,
        node_size=7,
        width=650,
        height=450,
    )
    chemin = d / f"pas_{t}.svg"
    chemin.write_text(image)

    ignorants = (etats == 0).sum()
    propagateurs = (etats == 1).sum()
    satures = (etats == 2).sum()
    dementeurs = (etats == 3).sum()
    dementeurs_satures = (etats == 4).sum()
    print(f"pas {t}, ignorants {ignorants}, propagateurs {propagateurs}, satures {satures}, propagateurs dementi {dementeurs}, dementi satures {dementeurs_satures}")

