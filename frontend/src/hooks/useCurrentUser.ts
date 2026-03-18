import { useAuth } from "../context/AuthContext";
import type { User } from "../types";

export function useCurrentUser(): User | null {
  return useAuth().currentUser;
}
