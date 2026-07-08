import "./globals.css";

export const metadata = {
  title: "MCP Agent Factory",
  description: "Guided OCI Enterprise AI MCP server deployment"
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
