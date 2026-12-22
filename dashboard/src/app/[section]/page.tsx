import Explore from "@/features/explore";
import Inference from "@/features/inference";
import Pipeline from "@/features/pipeline";
import Benchmark from "@/features/benchmark";
import { links } from "@/lib/navigation";
import Methodology from "@/features/methodology";
export const dynamicParams = false;
export function generateStaticParams() {
  return links.slice(1).map(([section]) => ({ section }));
}
export default async function Page({
  params,
}: {
  params: Promise<{ section: string }>;
}) {
  const { section } = await params;
  if (section === "privacy-utility" || section === "residual-risk")
    return <Explore risk={section === "residual-risk"} />;
  if (section === "inference") return <Inference />;
  if (section === "pipeline") return <Pipeline />;
  if (section === "benchmark") return <Benchmark />;
  return <Methodology />;
}
