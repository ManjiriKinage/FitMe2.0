import Link from "next/link";

export default function LandingHero() {
  return (
    <section className="text-left sm:text-center mt-9 sm:mt-12 lg:mt-12 flex flex-col items-start sm:items-center">
      <span className="inline-block rounded-full bg-[#eaf1ec] px-3.5 py-1 sm:py-1.5 text-xs font-semibold text-[#22332d]">
        AI-powered calorie tracker
      </span>

      <h1 className="text-[34px] sm:text-[46px] lg:text-[60px] leading-[1.12] sm:leading-[1.08] font-bold text-[#22332d] max-w-[880px] mt-3.5 sm:mt-5 tracking-tight">
        Track what you eat with{" "}
        <span className="text-[#5f7d61] sm:text-[#7c9a7e]">intelligent AI</span>
        <span className="hidden sm:inline"> and mindful precision</span>.
      </h1>

      <p className="text-[15px] sm:text-[18px] text-[#5b6b64] max-w-[620px] mt-3 sm:mt-5 leading-[1.5]">
        <span className="sm:hidden">
          Personal calorie goals, instant estimates for Indian meals and clear macros.
        </span>
        <span className="hidden sm:inline">
          Evidence-based calorie goals, instant AI estimates for Indian and global
          meals, and clear macro breakdowns.
        </span>
      </p>

      <div className="flex flex-col sm:flex-row gap-2.5 sm:gap-3 justify-center items-center mt-5 sm:mt-8 w-full sm:w-auto">
        <Link
          href="/register"
          className="h-12 sm:h-[52px] w-full sm:w-auto px-6 sm:px-8 rounded-[14px] sm:rounded-full bg-[#22332d] hover:bg-[#1a2722] text-white font-semibold text-[15px] inline-flex items-center justify-center transition-colors focus:outline-none focus:ring-2 focus:ring-[#22332d]/40 focus:ring-offset-2"
        >
          <span>Calculate your calorie target</span>
          <span className="hidden sm:inline ml-1.5">&rarr;</span>
        </Link>
        <Link
          href="/login"
          className="h-12 sm:h-[52px] w-full sm:w-auto px-6 sm:px-7 rounded-[12px] sm:rounded-full border border-[#dfe6e1] bg-white hover:bg-[#f6f9f7] text-[#22332d] font-semibold text-[13px] sm:text-[14px] inline-flex items-center justify-center transition-colors focus:outline-none focus:ring-2 focus:ring-[#7c9a7e]/40 focus:ring-offset-2"
        >
          <span className="sm:hidden">Sign in to dashboard</span>
          <span className="hidden sm:inline">Sign in</span>
        </Link>
      </div>
    </section>
  );
}

