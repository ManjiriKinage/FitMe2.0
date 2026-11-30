import Link from "next/link";

export default function LandingNavbar() {
  return (
    <nav
      aria-label="Main Navigation"
      className="w-full flex items-center justify-between"
    >
      <Link
        href="/"
        className="flex items-center gap-2.5 font-bold text-[20px] sm:text-[22px] text-[#22332d] focus:outline-none focus:ring-2 focus:ring-[#7c9a7e] rounded-xl"
        aria-label="FitMe Home"
      >
        <span
          className="w-9 h-9 sm:w-10 sm:h-10 rounded-[10px] sm:rounded-[12px] bg-[#22332d] text-white flex items-center justify-center text-[13px] sm:text-sm font-bold tracking-tight select-none"
          aria-hidden="true"
        >
          .fit
        </span>
        <span>FitMe</span>
      </Link>

      <div className="flex items-center gap-3 sm:gap-5">
        <Link
          href="/login"
          className="text-[14px] sm:text-sm font-semibold text-[#22332d] sm:text-[#5b6b64] hover:text-[#22332d] transition-colors px-1 sm:px-3 py-2 min-h-[44px] inline-flex items-center focus:outline-none focus:ring-2 focus:ring-[#7c9a7e] rounded-lg"
        >
          Log in
        </Link>
        <Link
          href="/register"
          className="hidden sm:inline-flex h-[44px] px-5 rounded-full bg-[#7c9a7e] hover:bg-[#6e8a70] text-white font-semibold text-sm items-center justify-center transition-colors focus:outline-none focus:ring-2 focus:ring-[#7c9a7e]/40 focus:ring-offset-2"
        >
          Get started &rarr;
        </Link>
      </div>
    </nav>
  );
}

