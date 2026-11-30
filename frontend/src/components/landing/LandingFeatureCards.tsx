import React from "react";

interface FeatureCardProps {
  badge: string;
  title: string;
  description: string;
  mobileTitle: string;
  mobileDesc: string;
  icon: React.ReactNode;
}

const FEATURE_CARDS: FeatureCardProps[] = [
  {
    badge: "Goals",
    title: "Science-based targets",
    description: "Daily calories calculated from your body and your goal.",
    mobileTitle: "Goals made for you",
    mobileDesc: "Daily calories calculated from your body and goal.",
    icon: (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
        <path d="M3 11l9-8 9 8v9H4z"></path>
      </svg>
    ),
  },
  {
    badge: "AI",
    title: "Snap or type your meal",
    description: "Instant nutrition for rotis, dals, curries and more.",
    mobileTitle: "Snap or type your meal",
    mobileDesc: "Instant nutrition for roti, dal, curries and more.",
    icon: (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
        <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"></path>
        <circle cx="12" cy="13" r="4"></circle>
      </svg>
    ),
  },
  {
    badge: "Private",
    title: "Your data stays yours",
    description: "Only you can see your logs and profile.",
    mobileTitle: "Private by design",
    mobileDesc: "Only you can see your logs and profile.",
    icon: (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
        <circle cx="12" cy="8" r="4"></circle>
        <path d="M4 21a8 8 0 0 1 16 0"></path>
      </svg>
    ),
  },
];

export default function LandingFeatureCards() {
  return (
    <section aria-label="Core Features" className="w-full mt-3 sm:mt-12 lg:mt-auto pt-2 sm:pt-8 pb-4">
      {/* Mobile Layout: Horizontal Icon + Title + Description Cards */}
      <div className="flex flex-col gap-3 md:hidden">
        {FEATURE_CARDS.map((card) => (
          <div
            key={card.badge}
            className="bg-white rounded-[16px] p-4 border border-[#e6ebe7] flex items-start gap-3.5"
          >
            <span
              className="w-10 h-10 rounded-[12px] bg-[#eaf1ec] text-[#22332d] flex items-center justify-center shrink-0"
              aria-hidden="true"
            >
              {card.icon}
            </span>
            <div className="flex flex-col">
              <b className="text-[14px] font-bold text-[#22332d]">{card.mobileTitle}</b>
              <p className="text-[13px] text-[#5b6b64] mt-0.5 leading-[1.45] m-0">
                {card.mobileDesc}
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* Desktop / Laptop Layout: 3 Columns with Pill Badges (100% Preserved) */}
      <div className="hidden md:grid md:grid-cols-3 gap-6">
        {FEATURE_CARDS.map((card) => (
          <article
            key={card.badge}
            className="bg-white rounded-[28px] p-6 shadow-[0_1px_3px_rgba(34,51,45,0.06)] border border-[#dfe6e1]/40 flex flex-col items-start transition-transform hover:-translate-y-0.5"
          >
            <span className="inline-block rounded-full bg-[#eaf1ec] px-3.5 py-1 text-xs font-semibold text-[#22332d]">
              {card.badge}
            </span>
            <h2 className="text-[18px] font-bold text-[#22332d] mt-3 mb-1.5">
              {card.title}
            </h2>
            <p className="text-[14px] text-[#5b6b64] leading-relaxed">
              {card.description}
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}

