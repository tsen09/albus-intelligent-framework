import banner from "@/assets/branding/albus-banner.webp";
import bannerDark from "@/assets/branding/albus-banner-dark.webp";
import icon from "@/assets/branding/albus-icon.webp";
import iconDark from "@/assets/branding/albus-icon-dark.webp";
import { cn } from "@/lib/utils";

const assets = {
  banner: { light: banner, dark: bannerDark },
  icon: { light: icon, dark: iconDark },
};

interface AlbusLogoProps {
  variant?: "banner" | "icon";
  theme?: "light" | "dark";
  className?: string;
}

export function AlbusLogo({
  variant = "icon",
  theme = "dark",
  className,
}: AlbusLogoProps) {
  return (
    <img
      src={assets[variant][theme]}
      alt="Albus"
      draggable={false}
      className={cn(
        "select-none object-contain",
        variant === "icon" ? "size-10" : "w-44",
        className,
      )}
    />
  );
}
