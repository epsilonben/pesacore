-- Script SQL pour créer les permissions de stock manquantes
-- et les assigner au rôle PLATFORM_SUPER_ADMIN

-- Créer les permissions de stock si elles n'existent pas
INSERT INTO weighing_permission (code, name, description, category, created_at, updated_at)
SELECT 'stock.view', 'Consulter Stock', 'Permet de consulter les informations de stock', 'stock', NOW(), NOW()
WHERE NOT EXISTS (SELECT 1 FROM weighing_permission WHERE code = 'stock.view');

INSERT INTO weighing_permission (code, name, description, category, created_at, updated_at)
SELECT 'stock.create', 'Créer Stock', 'Permet de créer de nouveaux éléments de stock', 'stock', NOW(), NOW()
WHERE NOT EXISTS (SELECT 1 FROM weighing_permission WHERE code = 'stock.create');

INSERT INTO weighing_permission (code, name, description, category, created_at, updated_at)
SELECT 'stock.edit', 'Modifier Stock', 'Permet de modifier les éléments de stock existants', 'stock', NOW(), NOW()
WHERE NOT EXISTS (SELECT 1 FROM weighing_permission WHERE code = 'stock.edit');

INSERT INTO weighing_permission (code, name, description, category, created_at, updated_at)
SELECT 'stock.delete', 'Supprimer Stock', 'Permet de supprimer des éléments de stock', 'stock', NOW(), NOW()
WHERE NOT EXISTS (SELECT 1 FROM weighing_permission WHERE code = 'stock.delete');

INSERT INTO weighing_permission (code, name, description, category, created_at, updated_at)
SELECT 'stock.manage_movements', 'Gérer Mouvements Stock', 'Permet de gérer les mouvements de stock', 'stock', NOW(), NOW()
WHERE NOT EXISTS (SELECT 1 FROM weighing_permission WHERE code = 'stock.manage_movements');

INSERT INTO weighing_permission (code, name, description, category, created_at, updated_at)
SELECT 'stock.manage_warehouses', 'Gérer Entrepôts', 'Permet de gérer les entrepôts et magasins', 'stock', NOW(), NOW()
WHERE NOT EXISTS (SELECT 1 FROM weighing_permission WHERE code = 'stock.manage_warehouses');

-- Assigner les permissions au rôle PLATFORM_SUPER_ADMIN
-- Obtenir l'ID du rôle PLATFORM_SUPER_ADMIN
-- Obtenir l'ID de l'utilisateur epsilonben

INSERT INTO weighing_rolepermission (role_id, permission_id, granted_by_id, granted_at, created_at, updated_at)
SELECT 
    r.id as role_id,
    p.id as permission_id,
    u.id as granted_by_id,
    NOW() as granted_at,
    NOW() as created_at,
    NOW() as updated_at
FROM weighing_role r
CROSS JOIN weighing_permission p
CROSS JOIN accounts_user u
WHERE r.name = 'PLATFORM_SUPER_ADMIN'
  AND p.code IN ('stock.view', 'stock.create', 'stock.edit', 'stock.delete', 'stock.manage_movements', 'stock.manage_warehouses')
  AND u.username = 'epsilonben'
  AND NOT EXISTS (
    SELECT 1 FROM weighing_rolepermission rp 
    WHERE rp.role_id = r.id 
      AND rp.permission_id = p.id
  );

-- Vérifier les permissions créées
SELECT 
    p.code,
    p.name,
    p.description,
    CASE WHEN rp.id IS NOT NULL THEN 'Assignée' ELSE 'Non assignée' END as status
FROM weighing_permission p
LEFT JOIN weighing_rolepermission rp ON p.id = rp.permission_id
LEFT JOIN weighing_role r ON rp.role_id = r.id AND r.name = 'PLATFORM_SUPER_ADMIN'
WHERE p.code LIKE 'stock.%'
ORDER BY p.code;
