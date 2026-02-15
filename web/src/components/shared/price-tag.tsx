import { formatPrice } from "@/lib/utils";

interface PriceTagProps {
  price: number;
  unit?: string;
}

export default function PriceTag({ price, unit = "/call" }: PriceTagProps) {
  return (
    <span className="font-mono text-foreground">
      {formatPrice(price)}
      <span className="text-text-muted">{unit}</span>
    </span>
  );
}
