# opnsense-ai-guard

Projet d’ISO OPNsense/FreeBSD sur mesure pour appliance x86_64 : pare-feu, Suricata IDS/IPS et IA locale légère pour la détection d’anomalies et l’analyse des alertes, avec validation humaine.

## Documentation

- [Spécification V1](docs/SPEC.md)
- [Contraintes de build](docs/BUILD.md)
- [Service IA](docs/AI.md)
- [Revue de sécurité](docs/SECURITY.md)
- [Validation](docs/VALIDATION.md)
- [Plan d’implémentation Spec Kit](specs/001-opnsense-ai-guard/plan.md)
- [Research — Phase 0](specs/001-opnsense-ai-guard/research.md)
- [Architecture — Phase 1](specs/001-opnsense-ai-guard/architecture.md)
- [Data model](specs/001-opnsense-ai-guard/data-model.md)
- [Quickstart](specs/001-opnsense-ai-guard/quickstart.md)
- [Contracts](specs/001-opnsense-ai-guard/contracts/)
- [Tasks Spec Kit](specs/001-opnsense-ai-guard/tasks.md)
- [Analyzer results](specs/001-opnsense-ai-guard/analysis/task_tree.md)

## Statut

Master de build Rust, service IA Python, plugin OPNsense, tests d’appliance, benchmark et runner d’acceptation implémentés. Seuls T034 et T036 restent bloqués par l’absence d’hôte FreeBSD/OPNsense.
