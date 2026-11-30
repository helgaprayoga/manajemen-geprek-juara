import { OperationsPage, type OperationsSection } from "@/features/_shared/OperationsPage";

type ProcurementSection = Extract<OperationsSection, "supplier-orders" | "purchase-orders" | "expenses" | "suppliers">;

export function ProcurementPage({ section }: { section: ProcurementSection }) {
  return <OperationsPage section={section} />;
}
