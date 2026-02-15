"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { Search } from "lucide-react";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

export interface FilterState {
  search: string;
  category: string;
  sort: string;
}

interface FilterBarProps {
  onFilterChange: (filters: FilterState) => void;
}

const CATEGORIES = [
  { value: "all", label: "All Categories" },
  { value: "nlp", label: "NLP" },
  { value: "vision", label: "Vision" },
  { value: "audio", label: "Audio" },
  { value: "data", label: "Data" },
  { value: "code", label: "Code" },
  { value: "search", label: "Search" },
];

const SORT_OPTIONS = [
  { value: "price_asc", label: "Price: Low" },
  { value: "price_desc", label: "Price: High" },
  { value: "latency_asc", label: "Latency: Low" },
  { value: "reliability", label: "Reliability" },
];

export default function FilterBar({ onFilterChange }: FilterBarProps) {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [search, setSearch] = useState(searchParams.get("q") || "");
  const [category, setCategory] = useState(
    searchParams.get("category") || "all"
  );
  const [sort, setSort] = useState(
    searchParams.get("sort") || "reliability"
  );

  const updateParams = useCallback(
    (updates: Partial<FilterState>) => {
      const params = new URLSearchParams(searchParams.toString());

      if (updates.search !== undefined) {
        if (updates.search) {
          params.set("q", updates.search);
        } else {
          params.delete("q");
        }
      }
      if (updates.category !== undefined) {
        if (updates.category && updates.category !== "all") {
          params.set("category", updates.category);
        } else {
          params.delete("category");
        }
      }
      if (updates.sort !== undefined) {
        params.set("sort", updates.sort);
      }

      // Reset to page 1 on filter change
      params.delete("page");

      router.push(`?${params.toString()}`, { scroll: false });
    },
    [router, searchParams]
  );

  // Emit filter changes
  useEffect(() => {
    onFilterChange({ search, category, sort });
  }, [search, category, sort, onFilterChange]);

  const handleSearchChange = useCallback(
    (value: string) => {
      setSearch(value);
      updateParams({ search: value });
    },
    [updateParams]
  );

  const handleCategoryChange = useCallback(
    (value: string) => {
      setCategory(value);
      updateParams({ category: value });
    },
    [updateParams]
  );

  const handleSortChange = useCallback(
    (value: string) => {
      setSort(value);
      updateParams({ sort: value });
    },
    [updateParams]
  );

  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
      {/* Search */}
      <div className="relative flex-1">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
        <Input
          placeholder="Search connectors..."
          value={search}
          onChange={(e) => handleSearchChange(e.target.value)}
          className="bg-surface border-uap-border pl-9"
        />
      </div>

      {/* Category */}
      <Select value={category} onValueChange={handleCategoryChange}>
        <SelectTrigger className="w-full bg-surface border-uap-border sm:w-[160px]">
          <SelectValue placeholder="Category" />
        </SelectTrigger>
        <SelectContent className="bg-elevated border-uap-border">
          {CATEGORIES.map((cat) => (
            <SelectItem key={cat.value} value={cat.value}>
              {cat.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {/* Sort */}
      <Select value={sort} onValueChange={handleSortChange}>
        <SelectTrigger className="w-full bg-surface border-uap-border sm:w-[160px]">
          <SelectValue placeholder="Sort by" />
        </SelectTrigger>
        <SelectContent className="bg-elevated border-uap-border">
          {SORT_OPTIONS.map((opt) => (
            <SelectItem key={opt.value} value={opt.value}>
              {opt.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
