// Services d'API
export { default as apiService } from './api';
export { default as authService } from './auth';
export { default as weighingService } from './weighing';
export { default as userService } from './users';
export * from './userAssignments';
export { default as siteService } from './sites';
export { default as dashboardService } from './dashboard';
export { default as emailService } from './email';

// Service Scale Agent (WebSocket)
export { default as scaleAgentService } from './scaleAgent';
export { pontBasculeService } from './pontBasculeService';

// Types et interfaces
export type { WeightData } from '../types/scaleAgent';
export type { ScaleAgentConfig, ScaleAgentStatus } from '../types/scaleAgent';
export type { PontBascule } from '../types/scaleAgent';
