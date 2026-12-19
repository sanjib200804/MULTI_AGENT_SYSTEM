import { useThemeContext } from "../context/ThemeContext";
import AnimatedThemeToggler from "./AnimatedThemeToggler";

export default function ThemeToggle() {
    const { theme, setTheme } = useThemeContext();

    return (
        <AnimatedThemeToggler
            theme={theme}
            onThemeChange={setTheme}
            duration={500}
            variant="circle"
            className="flex items-center justify-center size-9 p-2 rounded-full bg-black/5 hover:bg-black/10 dark:bg-white/10 dark:hover:bg-white/20 text-slate-800 dark:text-white transition-colors duration-200 ease-in-out cursor-pointer shadow-sm"
            title={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
            aria-label="Toggle theme"
        />
    );
}