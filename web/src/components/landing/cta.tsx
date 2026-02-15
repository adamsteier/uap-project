import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function CTA() {
  return (
    <section className="mx-auto max-w-4xl px-6 py-24">
      <div className="border-gradient glow-blue rounded-2xl bg-elevated p-10 text-center sm:p-16">
        <h2 className="text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
          Ready to Get Started?
        </h2>
        <p className="mx-auto mt-4 max-w-lg text-text-secondary">
          Create an account in seconds. No credit card required.
        </p>
        <div className="mt-8">
          <Button
            asChild
            size="lg"
            className="bg-gradient-brand text-white shadow-lg hover:bg-gradient-brand-hover hover:shadow-gateway/25 transition-all duration-300"
          >
            <Link href="/login">
              Start Building
              <ArrowRight className="ml-1 h-4 w-4" />
            </Link>
          </Button>
        </div>
      </div>
    </section>
  );
}
