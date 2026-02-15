import Hero from "@/components/landing/hero";
import Features from "@/components/landing/features";
import Capabilities from "@/components/landing/capabilities";
import CTA from "@/components/landing/cta";
import Footer from "@/components/layout/footer";

export default function HomePage() {
  return (
    <main className="min-h-screen bg-background">
      <Hero />
      <Features />
      <Capabilities />
      <CTA />
      <Footer />
    </main>
  );
}
