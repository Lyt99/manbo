import { api } from "./client";
import type { User } from "../types";

export interface SystemStatus {
  setup_required: boolean;
}

export interface SetupData {
  username: string;
  password: string;
  password_confirm: string;
}

export interface LoginData {
  username: string;
  password: string;
}

export function getSystemStatus(): Promise<SystemStatus> {
  return api.get<SystemStatus>("/system/status");
}

export function setupAdmin(data: SetupData): Promise<User> {
  return api.post<User>("/auth/setup", data);
}

export function login(data: LoginData): Promise<User> {
  return api.post<User>("/auth/login", data);
}

export function getMe(): Promise<User> {
  return api.get<User>("/auth/me");
}

export function logout(): Promise<void> {
  return api.post<void>("/auth/logout", {});
}
