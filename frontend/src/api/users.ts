import { api } from "./client";
import type { User } from "../types";

export interface UserCreateData {
  username: string;
  display_name: string;
  is_admin?: boolean;
}

export function listUsers() {
  return api.get<User[]>("/users");
}

export function createUser(data: UserCreateData) {
  return api.post<User>("/users", data);
}

export function deleteUser(id: string) {
  return api.delete(`/users/${id}`);
}
