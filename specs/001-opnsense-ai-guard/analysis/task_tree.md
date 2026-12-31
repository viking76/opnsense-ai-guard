# Task Tree Analysis
**File**: specs/001-opnsense-ai-guard/tasks.md
**Analyzed**: 2026-12-31T01:22:31.615817
**Thresholds**: Complexity ≤ 5, Context ≤ 100,000 tokens

## Tasks by Phase

### Phase 0

- **T001**: Créer `specs/001-opnsense-ai-guard/research.md` et figer la version OPNsense/FreeBSD et le système de build. [C:1 LOC:10 CTX:0] 🎯 (COMPLETED)
- **T002**: [P] Comparer l’intégration Suricata via plugin compatible et via port personnalisé. [C:2 LOC:15 CTX:0] 🎯 (COMPLETED)
- **T003**: [P] Définir les algorithmes d’IA locale légère, les entrées et l’empreinte mémoire. [C:2 LOC:50 CTX:0] 🎯 (COMPLETED)
- **T004**: [P] Confirmer le matériel de référence, les interfaces réseau et la stratégie de mise à jour. [C:2 LOC:15 CTX:0] 🎯 (COMPLETED)

### Phase 1

- **T005**: Produire `architecture.md`, `data-model.md`, `quickstart.md` et `contracts/`, après T001 à T004. [C:6 LOC:140 CTX:0] (COMPLETED) → T001, T002, T003, T004

### Phase 2

- **T006**: Créer l’arborescence proposée `build/` et `tests/` selon `plan.md`. [C:3 LOC:33 CTX:0] 🎯 (COMPLETED) → T005
- **T007**: Implémenter le master de build unique en Rust dans `build/src/` avec les commandes build, test, verify et clean. [C:3 LOC:198 CTX:0] 🎯 (COMPLETED) → T006
- **T008**: Créer le manifeste de build avec versions, dépendances, options et cible x86_64. [C:4 LOC:110 CTX:0] 🎯 (COMPLETED) → T006
- **T009**: Encapsuler les scripts OPNsense/FreeBSD existants dans `build/scripts/`. [C:4 LOC:110 CTX:0] 🎯 (COMPLETED) → T006
- **T010**: Ajouter les journaux, codes d’erreur et l’arrêt propre en cas d’échec dans le master. [C:5 LOC:130 CTX:0] 🎯 (COMPLETED) → T007, T008, T009
- **T011**: [P] Ajouter les tests de build reproductible dans `tests/build/`. [C:4 LOC:72 CTX:0] 🎯 (COMPLETED) → T007, T008
- **T012**: [P] Mettre à jour `docs/BUILD.md` avec l’usage du master. [C:3 LOC:22 CTX:0] 🎯 (COMPLETED) → T007

### Phase 3

- **T013**: [P] [US1] Ajouter les tests de boot et d’installation ISO dans `tests/iso/`. [C:5 LOC:78 CTX:0] 🎯 (COMPLETED) → T010, T011, T012
- **T014**: [P] [US1] Ajouter les tests routage, NAT, VLAN et filtrage dans `tests/iso/`. [C:5 LOC:78 CTX:0] 🎯 (COMPLETED) → T010, T011, T012
- **T015**: [US1] Implémenter l’assemblage de l’ISO OPNsense x86_64 UEFI dans le master de build. [C:5 LOC:360 CTX:0] 🎯 (COMPLETED) → T013, T014
- **T016**: [US1] Configurer routage, NAT, VLAN et règles pare-feu via l’intégration OPNsense confirmée. [C:3 LOC:88 CTX:0] 🎯 (COMPLETED) → T015
- **T017**: [US1] Implémenter l’installation et la configuration initiale avec administration web OPNsense. [C:4 LOC:220 CTX:0] 🎯 (COMPLETED) → T016
- **T018**: [US1] Documenter la sauvegarde et la restauration dans `docs/`. [C:1 LOC:10 CTX:0] 🎯 (COMPLETED) → T017

### Phase 4

- **T019**: [P] [US2] Ajouter les tests de détection Suricata dans `tests/ids/`. [C:2 LOC:66 CTX:0] 🎯 (COMPLETED) → T018
- **T020**: [P] [US2] Ajouter les tests de blocage IPS dans `tests/ids/`. [C:2 LOC:66 CTX:0] 🎯 (COMPLETED) → T018
- **T021**: [US2] Intégrer Suricata selon le choix documenté dans `research.md`. [C:3 LOC:72 CTX:0] 🎯 (COMPLETED) → T019, T020
- **T022**: [US2] Configurer le mode IDS et la gestion des signatures. [C:2 LOC:44 CTX:0] 🎯 (COMPLETED) → T021
- **T023**: [US2] Configurer le mode IPS avec règles de blocage validées par un administrateur. [C:2 LOC:88 CTX:0] 🎯 (COMPLETED) → T022
- **T024**: [US2] Centraliser les alertes Suricata et les journaux du pare-feu pour consultation. [C:3 LOC:110 CTX:0] 🎯 (COMPLETED) → T023

### Phase 5

- **T025**: [P] [US3] Ajouter les tests d’absence d’appels externes dans `tests/ai/`. [C:2 LOC:66 CTX:0] 🎯 (COMPLETED) → T024
- **T026**: [P] [US3] Ajouter les tests d’absence de blocage automatique par l’IA dans `tests/ai/`. [C:2 LOC:66 CTX:0] 🎯 (COMPLETED) → T024
- **T027**: [P] [US3] Ajouter les tests des scores, corrélations et résumés dans `tests/ai/`. [C:2 LOC:66 CTX:0] 🎯 (COMPLETED) → T024
- **T028**: [US3] Implémenter la détection d’anomalies statistiques à partir des journaux locaux. [C:4 LOC:390 CTX:0] 🎯 (COMPLETED) → T025, T026, T027
- **T029**: [US3] Implémenter la corrélation des alertes et le regroupement en incidents. [C:3 LOC:220 CTX:0] 🎯 (COMPLETED) → T028
- **T030**: [US3] Implémenter les résumés extractifs et recommandations de triage. [C:3 LOC:220 CTX:0] 🎯 (COMPLETED) → T029
- **T031**: [US3] Intégrer les analyses IA dans l’interface d’administration OPNsense. [C:3 LOC:330 CTX:0] 🎯 (COMPLETED) → T030
- **T032**: [US3] Implémenter la désactivation de l’IA et le fonctionnement dégradé sécurisé. [C:3 LOC:110 CTX:0] 🎯 (COMPLETED) → T031

### Phase 6

- **T033**: [P] Compléter la documentation installation, build et utilisation dans `docs/`. [C:1 LOC:13 CTX:0] 🎯 (COMPLETED) → T032
- **T034**: Mesurer la consommation de ressources sur le matériel de référence. [C:3 LOC:110 CTX:0] 🎯 (BLOCKED) → T032
- **T035**: Réaliser la revue de sécurité : authentification, journalisation et absence de secrets dans l’ISO. [C:4 LOC:110 CTX:0] 🎯 (COMPLETED) → T032
- **T036**: Exécuter tous les critères d’acceptation de `SPEC.md` et valider `quickstart.md`. [C:4 LOC:260 CTX:0] 🎯 (BLOCKED) → T033, T034, T035

## Parallelization Opportunities

- **Phase 0**: T001, T002, T003, T004 (save ~1.5 days, risk: medium)
- **Phase 3**: T013, T014 (save ~1.0 days, risk: medium)
- **Phase 4**: T019, T020 (save ~1.0 days, risk: medium)
- **Phase 5**: T025, T026, T027 (save ~2.0 days, risk: medium)
- **Phase 6**: T033, T034, T035 (save ~2.0 days, risk: medium)
