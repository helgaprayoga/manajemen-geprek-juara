import { OperationsPage, type OperationsSection } from "@/features/_shared/OperationsPage";

type CatalogSection = Extract<OperationsSection, "master-menu" | "master-items">;

export function CatalogPage({ section }: { section: CatalogSection }) {
  return <OperationsPage section={section} />;
}
