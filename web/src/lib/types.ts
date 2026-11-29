export type ActorType = "staff" | "customer";

export interface AuthUser {
  id: number;
  email: string;
  full_name: string;
  roles: string[];
  permissions: string[];
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  actor_type: ActorType;
  user: AuthUser;
}

export interface Me {
  actor_type: ActorType;
  user_id: number | null;
  customer_id: number | null;
  email: string | null;
  full_name: string | null;
  roles: string[];
  permissions: string[];
  scope_all: boolean;
  branch_ids: number[];
  area_ids: number[];
  warehouse_ids: number[];
}

export interface Area {
  id: number;
  code: string;
  name: string;
}

export interface Branch {
  id: number;
  area_id: number;
  code: string;
  name: string;
  is_active: boolean;
}

export interface Warehouse {
  id: number;
  branch_id: number | null;
  code: string;
  name: string;
  type: string;
}

export interface Health {
  status: string;
  version: string;
  time: string;
  databases: Record<string, string>;
}

export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
    details?: unknown;
  };
}
