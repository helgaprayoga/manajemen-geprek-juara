import type {
  Area,
  AuthUser,
  Branch,
  Health,
  Me,
  TokenResponse,
} from "@/lib/types";

const MOCK_EMAIL_KEY = "geprek.mock.email";

type MockAccount = {
  full_name: string;
  roles: string[];
  permissions: string[];
  scope_all: boolean;
  branch_ids: number[];
  area_ids: number[];
};

const ACCOUNTS: Record<string, MockAccount> = {
  "owner@geprekjuara.test": {
    full_name: "Owner Demo",
    roles: ["owner"],
    permissions: ["*"],
    scope_all: true,
    branch_ids: [1, 2, 3],
    area_ids: [1, 2],
  },
  "area.manager@geprekjuara.test": {
    full_name: "Area Manager Demo",
    roles: ["area_manager"],
    permissions: [
      "org.read",
      "reports.read",
      "approvals.read",
      "knowledge.read",
      "decision.read",
      "expert.read",
      "executive.read",
    ],
    scope_all: false,
    branch_ids: [1, 2],
    area_ids: [1],
  },
  "kasir@geprekjuara.test": {
    full_name: "Kasir Demo",
    roles: ["kasir"],
    permissions: ["org.read"],
    scope_all: false,
    branch_ids: [1],
    area_ids: [],
  },
};

export const mockAreas: Area[] = [
  { id: 1, code: "JKT", name: "Jakarta" },
  { id: 2, code: "BDG", name: "Bandung" },
];

export const mockBranches: Branch[] = [
  { id: 1, area_id: 1, code: "KMG", name: "Cabang Kemang", is_active: true },
  { id: 2, area_id: 1, code: "TBT", name: "Cabang Tebet", is_active: true },
  { id: 3, area_id: 2, code: "DGO", name: "Cabang Dago", is_active: true },
];

export function mockBranchesForCurrentUser(): Branch[] {
  const me = mockMe();
  return mockBranches.filter((branch) => me.branch_ids.includes(branch.id));
}

export const mockUsers: AuthUser[] = Object.entries(ACCOUNTS).map(
  ([email, account], index) => ({
    id: index + 1,
    email,
    full_name: account.full_name,
    roles: account.roles,
    permissions: account.permissions,
  }),
);

export const mockHealth: Health = {
  status: "ok",
  version: "0.1.0",
  time: new Date().toISOString(),
  databases: {
    tps: "ok",
    oas: "ok",
    kms: "ok",
    mis: "ok",
    dss: "ok",
    es: "ok",
    eis: "ok",
  },
};

export function mockLogin(email: string, password: string): TokenResponse {
  const account = ACCOUNTS[email.toLowerCase()];
  if (!account || password !== "Geprek123!") {
    throw new Error("Email atau password salah");
  }
  localStorage.setItem(MOCK_EMAIL_KEY, email.toLowerCase());
  const user: AuthUser = {
    id: Object.keys(ACCOUNTS).indexOf(email.toLowerCase()) + 1,
    email: email.toLowerCase(),
    full_name: account.full_name,
    roles: account.roles,
    permissions: account.permissions,
  };
  return {
    access_token: "mock-access",
    refresh_token: "mock-refresh",
    token_type: "Bearer",
    actor_type: "staff",
    user,
  };
}

export function mockMe(): Me {
  const email = localStorage.getItem(MOCK_EMAIL_KEY) ?? "owner@geprekjuara.test";
  const account = ACCOUNTS[email] ?? ACCOUNTS["owner@geprekjuara.test"];
  return {
    actor_type: "staff",
    user_id: Object.keys(ACCOUNTS).indexOf(email) + 1,
    customer_id: null,
    email,
    full_name: account.full_name,
    roles: account.roles,
    permissions: account.permissions,
    scope_all: account.scope_all,
    branch_ids: account.branch_ids,
    area_ids: account.area_ids,
    warehouse_ids: [],
  };
}

export function mockLogout() {
  localStorage.removeItem(MOCK_EMAIL_KEY);
}
