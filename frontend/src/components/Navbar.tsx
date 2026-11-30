"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { supabase } from "@/lib/supabase";
import { Home, Dumbbell, TrendingUp, Target, User, LogOut, Plus } from "lucide-react";

interface NavbarProps {
  onOpenAddFood?: () => void;
  onOpenScanMeal?: () => void;
  userFullName?: string;
}

export default function Navbar({ userFullName, onOpenAddFood, onOpenScanMeal }: NavbarProps) {
  const pathname = usePathname();
  const router = useRouter();

  const handleLogout = async () => {
    try {
      await supabase.auth.signOut();
      router.replace("/login");
    } catch (err) {
      console.error("Logout failed:", err);
    }
  };

  const navItems = [
    { href: "/home", label: "Home", icon: Home },
    { href: "/exercise", label: "Exercise", icon: Dumbbell },
    { href: "/progress", label: "Progress", icon: TrendingUp, badge: "1" },
    { href: "/goals", label: "Set up goals", icon: Target },
    { href: "/profile", label: "Profile", icon: User },
  ];

  const getInitials = (name?: string) => {
    if (!name || !name.trim()) return "ME";
    const parts = name.trim().split(/\s+/);
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
  };

  const displayName = userFullName || "FitMe User";
  const initials = getInitials(userFullName);

  return (
    <>
      {/* Desktop Sidebar (matches Main.dc.html) */}
      <aside className="hidden md:flex flex-col w-[260px] flex-none bg-[#22332d] rounded-[28px] p-6 py-6 px-4 self-stretch min-h-[920px] transition-all">
        {/* Brand Logo & Subtitle */}
        <Link
          href="/home"
          className="flex items-center gap-3 px-2 pb-7 focus:outline-none focus:ring-2 focus:ring-[#7c9a7e] rounded-xl"
          aria-label="FitMe Home"
        >
          <div
            className="w-12 h-12 rounded-full bg-[#3d5247] text-[#b7cdb9] flex items-center justify-center font-bold text-xl select-none flex-shrink-0"
            aria-hidden="true"
          >
            .F
          </div>
          <div>
            <div className="text-white font-bold text-[20px] leading-tight">FitMe</div>
            <div className="text-[#b7cdb9] text-[12px] font-normal leading-tight">INDB Nutrition</div>
          </div>
        </Link>

        {/* Navigation Items */}
        <nav aria-label="Sidebar Navigation" className="flex flex-col gap-2">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`relative flex items-center justify-between px-4 py-3 rounded-[14px] text-[15px] font-medium transition-colors ${
                  isActive
                    ? "bg-[#7c9a7e] text-white"
                    : "text-[#dfe9e2] hover:bg-[#2d4238] hover:text-white"
                }`}
              >
                <div className="flex items-center gap-3">
                  <Icon className="w-5 h-5 flex-shrink-0" aria-hidden="true" />
                  <span>{item.label}</span>
                </div>
                {item.badge && !isActive && (
                  <span className="min-w-[20px] h-5 px-1 rounded-full bg-[#7c9a7e] text-white text-[11px] font-bold flex items-center justify-center border border-[#22332d]">
                    {item.badge}
                  </span>
                )}
              </Link>
            );
          })}
        </nav>

        {/* Spacer */}
        <div className="flex-1" />

        {/* User Badge & Logout */}
        <div className="border-t border-[#3d5247] pt-4 flex items-center gap-3">
          <div
            className="w-10 h-10 rounded-full bg-[#3d5247] text-[#b7cdb9] flex items-center justify-center font-bold text-[13px] select-none flex-shrink-0"
            aria-hidden="true"
          >
            {initials}
          </div>
          <div className="flex-1 min-w-0">
            <div className="text-white font-semibold text-[14px] truncate leading-tight">
              {displayName}
            </div>
            <div className="text-[#b7cdb9] text-[12px] leading-tight">Personalized</div>
          </div>
          <button
            onClick={handleLogout}
            aria-label="Log out"
            className="w-10 h-10 rounded-full border border-[#3d5247] bg-transparent text-[#b7cdb9] hover:bg-[#3d5247] hover:text-white flex items-center justify-center transition-colors focus:outline-none focus:ring-2 focus:ring-[#7c9a7e]"
          >
            <LogOut className="w-[18px] h-[18px]" aria-hidden="true" />
          </button>
        </div>
      </aside>

      {/* Mobile Fixed Bottom Navigation Bar (Matches MHome.dc.html & MProfile.dc.html) */}
      <nav
        aria-label="Main"
        className="md:hidden fixed bottom-0 left-0 right-0 h-[72px] bg-white border-t border-[#e6ebe7] flex justify-around items-center px-2 z-40 shadow-[0_-2px_10px_rgba(0,0,0,0.03)]"
      >
        <Link
          href="/home"
          className={`flex flex-col items-center gap-1 min-w-[56px] text-[10.5px] font-semibold transition-colors ${
            pathname === "/home" ? "text-[#22332d]" : "text-[#5b6b64]"
          }`}
        >
          <Home className="w-[22px] h-[22px]" strokeWidth={pathname === "/home" ? 2.5 : 2} />
          <span>Home</span>
        </Link>

        <Link
          href="/exercise"
          className={`flex flex-col items-center gap-1 min-w-[56px] text-[10.5px] font-semibold transition-colors ${
            pathname === "/exercise" ? "text-[#22332d]" : "text-[#5b6b64]"
          }`}
        >
          <Dumbbell className="w-[22px] h-[22px]" strokeWidth={pathname === "/exercise" ? 2.5 : 2} />
          <span>Exercise</span>
        </Link>

        {/* Center Floating Action Button (FAB) */}
        <button
          type="button"
          onClick={() => {
            if (onOpenAddFood) {
              onOpenAddFood();
            } else {
              router.push("/home?action=add_food");
            }
          }}
          aria-label="Add food"
          className="w-[56px] h-[56px] rounded-full bg-[#7c9a7e] text-white flex items-center justify-center -mt-6 border-4 border-[#faf9f6] shadow-md hover:bg-[#6e8a70] active:scale-95 transition-all focus:outline-none focus:ring-2 focus:ring-[#7c9a7e]"
        >
          <Plus className="w-7 h-7" strokeWidth={2.5} />
        </button>

        <Link
          href="/progress"
          className={`flex flex-col items-center gap-1 min-w-[56px] text-[10.5px] font-semibold transition-colors ${
            pathname === "/progress" ? "text-[#22332d]" : "text-[#5b6b64]"
          }`}
        >
          <TrendingUp className="w-[22px] h-[22px]" strokeWidth={pathname === "/progress" ? 2.5 : 2} />
          <span>Progress</span>
        </Link>

        <Link
          href="/profile"
          className={`flex flex-col items-center gap-1 min-w-[56px] text-[10.5px] font-semibold transition-colors ${
            pathname === "/profile" ? "text-[#22332d]" : "text-[#5b6b64]"
          }`}
        >
          <User className="w-[22px] h-[22px]" strokeWidth={pathname === "/profile" ? 2.5 : 2} />
          <span>Profile</span>
        </Link>
      </nav>
    </>
  );
}
