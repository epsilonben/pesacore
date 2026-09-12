/**
 * Types pour la gestion des permissions côté frontend
 */

export interface Permission {
  id: number;
  code: string;
  name: string;
  display_name: string;
  description: string;
  category: string;
  access_level: 'read' | 'write' | 'admin';
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Role {
  id: number;
  name: string;
  display_name: string;
  description: string;
  is_active: boolean;
  is_system_role: boolean;
  created_at: string;
  updated_at: string;
  permissions_count?: number;
  users_count?: number;
}

export interface RolePermission {
  id: number;
  role: number;
  permission: number;
  access_level: 'read' | 'write' | 'admin';
  granted_at: string;
  granted_by: number;
}

export interface UserRole {
  id: number;
  user: number;
  user_username: string;
  user_email: string;
  user_full_name: string;
  role: number;
  role_name: string;
  role_description: string;
  assigned_at: string;
  assigned_by: number;
  assigned_by_username: string;
  is_active: boolean;
  expires_at?: string;
}

export interface PermissionFormData {
  code: string;
  name: string;
  display_name: string;
  description: string;
  category: string;
  access_level: 'read' | 'write' | 'admin';
}

export interface RoleFormData {
  name: string;
  display_name: string;
  description: string;
  is_system_role: boolean;
}

export interface PermissionCategory {
  name: string;
  permissions: Permission[];
}

export interface RoleWithPermissions extends Role {
  permissions: Permission[];
}

export interface PermissionStats {
  total_permissions: number;
  active_permissions: number;
  inactive_permissions: number;
  permissions_by_category: Record<string, number>;
  permissions_by_access_level?: Record<string, number>;
  unassigned_permissions?: number;
}

export interface RoleSummaryItem {
  id: number;
  name: string;
  display_name: string;
  permissions_count: number;
  users_count: number;
  is_active: boolean;
  is_system_role?: boolean;
}

export interface RoleStats {
  total_roles: number;
  active_roles: number;
  inactive_roles: number;
  system_roles: number;
  custom_roles: number;
  total_role_permissions?: number;
  roles_summary?: RoleSummaryItem[];
}

export interface PermissionManagementStats {
  permissions: PermissionStats;
  roles: RoleStats;
}

// Types pour les filtres et la pagination
export interface PermissionFilters {
  category?: string;
  access_level?: string;
  is_active?: boolean;
  search?: string;
}

export interface RoleFilters {
  is_active?: boolean;
  is_system_role?: boolean;
  search?: string;
}

export interface PaginationParams {
  page: number;
  page_size: number;
  ordering?: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next?: string;
  previous?: string;
  results: T[];
}

// Types pour les actions
export interface AssignPermissionToRoleData {
  role_id: number;
  permission_id: number;
  access_level: 'read' | 'write' | 'admin';
}

export interface RemovePermissionFromRoleData {
  role_id: number;
  permission_id: number;
}

export interface AssignRoleToUserData {
  user_id: number;
  role_id: number;
  expires_at?: string;
}

export interface RemoveRoleFromUserData {
  user_id: number;
  role_id: number;
}

// Types pour les modales
export interface PermissionModalProps {
  isOpen: boolean;
  onClose: () => void;
  permission?: Permission;
  onSave: (permission: PermissionFormData) => void;
}

export interface RoleModalProps {
  isOpen: boolean;
  onClose: () => void;
  role?: Role;
  onSave: (role: RoleFormData) => void;
}

export interface AssignPermissionModalProps {
  isOpen: boolean;
  onClose: () => void;
  role: Role;
  availablePermissions: Permission[];
  assignedPermissions: Permission[];
  onAssign: (data: AssignPermissionToRoleData) => void;
  onRemove: (data: RemovePermissionFromRoleData) => void;
}

// Types pour les hooks
export interface UsePermissionsReturn {
  permissions: Permission[];
  roles: Role[];
  loading: boolean;
  error: string | null;
  stats: PermissionManagementStats | null;
  refreshData: () => Promise<void>;
  createPermission: (data: PermissionFormData) => Promise<Permission>;
  updatePermission: (id: number, data: PermissionFormData) => Promise<Permission>;
  deletePermission: (id: number) => Promise<void>;
  createRole: (data: RoleFormData) => Promise<Role>;
  updateRole: (id: number, data: RoleFormData) => Promise<Role>;
  deleteRole: (id: number) => Promise<void>;
  assignPermissionToRole: (data: AssignPermissionToRoleData) => Promise<void>;
  removePermissionFromRole: (data: RemovePermissionFromRoleData) => Promise<void>;
  getRolePermissions: (roleId: number) => Promise<Permission[]>;
  getPermissionsByCategory: () => Promise<PermissionCategory[]>;
  getRoleUsers: (roleId: number) => Promise<UserRole[]>;
}
