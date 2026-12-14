# Matrice permissions cibles — traçabilité

| Code | Domaine | Actions |
|------|---------|---------|
| `lot.read` | Lots | Liste, détail, searchable |
| `lot.create` | Lots | Création, auto-création pesée |
| `lot.update` | Lots | Statut, notes, start-path, mise-en-magasin |
| `path.admin` | Parcours | CRUD définitions, versions, publish |
| `stock.lot` | Stock lot | Lecture stocks-lot, summary |
| `transfer.read` / `transfer.create` / `transfer.execute` | Transferts | CRUD + cycle |
| `sales.read` / `sales.create` / `sales.confirm` | Commerce | Dossiers, factures |
| `tariff.admin` | Tarifs | CRUD TariffConfig |

V1 : ViewSets sous `IsAuthenticated` (aligné stock existant). Brancher `HasPermission` progressivement comme pour la pesée.
