import { OperationsPage, type OperationsSection } from "@/features/_shared/OperationsPage";

type DistributionSection = Extract<OperationsSection, "requests" | "receiving" | "opname" | "shipments">;

export function DistributionPage({ section }: { section: DistributionSection }) {
  return <OperationsPage section={section} />;
}
