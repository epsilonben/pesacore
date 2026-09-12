/**
 * Script de test pour la nouvelle architecture multi-tenant côté frontend
 */

import { PLATFORM_ROLES, OPERATIONAL_ROLES, PERMISSIONS } from './types/permissions';

// Test des types de permissions
console.log('🧪 Test des types de permissions...');

// Vérifier que les rôles de plateforme sont définis
console.log('Rôles de plateforme:', Object.values(PLATFORM_ROLES));
console.log('Rôles opérationnels:', Object.values(OPERATIONAL_ROLES));

// Vérifier que les nouvelles permissions multi-tenant sont définies
const multiTenantPermissions = [
  PERMISSIONS.TENANT_MANAGEMENT_VIEW,
  PERMISSIONS.TENANT_MANAGEMENT_CREATE,
  PERMISSIONS.TENANT_MANAGEMENT_EDIT,
  PERMISSIONS.TENANT_MANAGEMENT_DELETE,
  PERMISSIONS.TENANT_MANAGEMENT_BLOCK,
  PERMISSIONS.TENANT_MANAGEMENT_UNBLOCK,
  PERMISSIONS.SITE_MANAGEMENT_VIEW,
  PERMISSIONS.SITE_MANAGEMENT_CREATE,
  PERMISSIONS.SITE_MANAGEMENT_EDIT,
  PERMISSIONS.SITE_MANAGEMENT_DELETE,
  PERMISSIONS.SITE_MANAGEMENT_SWITCH,
  PERMISSIONS.USER_TENANT_MANAGEMENT_VIEW,
  PERMISSIONS.USER_TENANT_MANAGEMENT_CREATE,
  PERMISSIONS.USER_TENANT_MANAGEMENT_EDIT,
  PERMISSIONS.USER_TENANT_MANAGEMENT_DELETE,
  PERMISSIONS.USER_TENANT_MANAGEMENT_ASSIGN_ROLES,
  PERMISSIONS.TENANT_INVITATION_VIEW,
  PERMISSIONS.TENANT_INVITATION_CREATE,
  PERMISSIONS.TENANT_INVITATION_ACCEPT,
  PERMISSIONS.TENANT_INVITATION_CANCEL,
];

console.log('Permissions multi-tenant:', multiTenantPermissions);

// Test des permissions par rôle
import { PLATFORM_ROLE_PERMISSIONS, OPERATIONAL_ROLE_PERMISSIONS } from './types/permissions';

console.log('Permissions par rôle de plateforme:', Object.keys(PLATFORM_ROLE_PERMISSIONS));
console.log('Permissions par rôle opérationnel:', Object.keys(OPERATIONAL_ROLE_PERMISSIONS));

// Vérifier que chaque rôle a des permissions
Object.entries(PLATFORM_ROLE_PERMISSIONS).forEach(([role, permissions]) => {
  console.log(`Rôle ${role}: ${permissions.length} permissions`);
});

Object.entries(OPERATIONAL_ROLE_PERMISSIONS).forEach(([role, permissions]) => {
  console.log(`Rôle ${role}: ${permissions.length} permissions`);
});

console.log('✅ Tests des types terminés !');
