# Analyse de 3 échecs (L2)

## 1. Q01 texte — « Que signifie E41 pompe A ? »
- **Attendu** : `codes_alarme_pompe_a` p.2
- **Obtenu** : `manuel_pompe_a` rang 10
- **Cause** : le manuel mentionne aussi E41 (seuil 85 °C, piège PIEGE-04) et domine l’embedding BGE-M3.
- **Piste** : boost lexical des codes d’alarme / filtre `type_document=codes_alarme` (hybride semaine 5).

## 2. Q03 texte — couple de vidange v2
- **Attendu** : `proc_vidange_pompe_a_v2` p.3
- **Obtenu** : même document en tête mais autre page (p.1)
- **Cause** : scoring page-niveau trop strict ; le bon document est trouvé, pas la page exacte.
- **Piste** : matcher document_id prioritaire ; augmenter chevauchement autour des couples N·m.

## 3. Q14 multimodal photo panneau pompe A
- **Attendu** : `photo_panneau_pompe_a`
- **Obtenu** : parfois `proc_vidange` figures (CLIP)
- **Cause** : peu d’images indexées ; similarité CLIP faible sur rendus synthétiques proches (PIEGE-01).
- **Piste** : indexer toutes les photos du corpus ; benchmark encodeur CLIP alternatif déjà prévu.
