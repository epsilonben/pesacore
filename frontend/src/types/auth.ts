export interface User {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name?: string;
  is_active: boolean;
  is_staff: boolean;
  is_superuser: boolean;
  date_joined: string;
  last_login: string;
  twofa_enabled?: boolean;
  role?: {
    name: string;
  };
  default_site?: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface TwoFactorVerifyRequest {
  code: string;
}

export interface LoginResponse {
  success: boolean;
  message: string;
  data: {
    access_token: string;
    refresh_token: string;
    user: User;
    two_factor_required?: boolean;
  };
}

export interface TwoFactorSetupRequest {
  secret: string;
  code: string;
}

export interface EmailVerificationRequest {
  email: string;
}

export interface BackupCodeRequest {
  code: string;
}

export interface TwoFactorStatus {
  is_enabled: boolean;
  backup_codes_count: number;
}

export interface UserProfile {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name?: string;
  is_active: boolean;
  is_staff: boolean;
  is_superuser: boolean;
  date_joined: string;
  last_login: string;
  twofa_enabled?: boolean;
  role?: {
    name: string;
  };
  default_site?: string;
  sites?: Array<{
    id: number;
    name: string;
    is_default: boolean;
    tenant?: {
      id: number;
      name: string;
      code: string;
    };
  }>;
}