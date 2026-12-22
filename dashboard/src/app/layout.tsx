import "@fontsource-variable/inter/index.css";
import "@/styles/base.css";
import "@/styles/d3.css";
import "@/styles/inference.css";
import "@/styles/final.css";
import Shell from "@/components/layout/shell";
export const metadata = {
  title: "BankPrivacy Lab · Nghiên cứu quyền riêng tư",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
