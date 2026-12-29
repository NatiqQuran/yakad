import { Center, PageShell } from "@yakad/ui";
import { ThemeProvider } from "@yakad/ui/client";
import { YakadThemeHead } from "@yakad/ui";

import LogoMark from "@/assets/LogoMark";
import { AppHeader } from "@/components/AppHeader";

export default function App() {
    return (
        <>
            <YakadThemeHead
                colorScheme="expressive"
                defaultTheme="system"
                seedColor="#2865F3"
            />
            <ThemeProvider
                defaultTheme="system"
                colorScheme="expressive"
                seedColor="#2865F3"
            >
                <PageShell header={<AppHeader />}>
                    <Center minHeight="calc(100dvh - 4rem)">
                        <LogoMark size={180} title="Yakad" />
                    </Center>
                </PageShell>
            </ThemeProvider>
        </>
    );
}
